"""Adversarial persistence tests for the research-only SQLite nonce journal."""
from __future__ import annotations

import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

from origen.timestamp_nonce_challenge_v1 import (
    TimestampNonceChallengeV1,
    timestamp_nonce_challenge_sha256,
)
from origen.sqlite_nonce_challenge_journal_v1 import (
    NonceChallengeConflict,
    NonceChallengeJournalError,
    NonceChallengeExpired,
    NonceChallengeNotFound,
    NonceReuseError,
    SQLiteTimestampNonceChallengeJournalV1,
)

UTC = timezone.utc
NOW = datetime(2026, 11, 30, 18, 0, tzinfo=UTC)
BINDING = "b" * 64
CONTEXT = "a" * 64


def _challenge(
    *,
    challenge_id="challenge-1",
    backend="backend-a",
    state_generation=7,
    context_digest=CONTEXT,
    policy_nonce=1001,
    custody_nonce=1002,
    nested_nonce=None,
    receipt_nonce=None,
    issued_at=NOW,
    expires_at=NOW + timedelta(seconds=30),
):
    return TimestampNonceChallengeV1(
        challenge_id=challenge_id,
        policy_domain="origen.chispazo.classic.provenance",
        state_backend_id=backend,
        policy_timestamp_nonce=policy_nonce,
        custody_timestamp_nonce=custody_nonce,
        state_generation=state_generation,
        root_generation=3,
        physical_trust_context_generation=5,
        physical_trust_context_sha256=context_digest,
        issued_at_utc=issued_at,
        expires_at_utc=expires_at,
        nested_signature_bundle_timestamp_nonce=nested_nonce,
        receipt_timestamp_nonce=receipt_nonce,
    )


def _read(tx, challenge, *, binding=BINDING, now=NOW):
    return tx.read(
        policy_domain=challenge.policy_domain,
        state_backend_id=challenge.state_backend_id,
        expected_state_generation=challenge.state_generation,
        expected_root_generation=challenge.root_generation,
        expected_physical_trust_context_generation=(
            challenge.physical_trust_context_generation
        ),
        expected_physical_trust_context_sha256=(
            challenge.physical_trust_context_sha256
        ),
        expected_provider_binding_sha256=binding,
        now_utc=now,
    )


def _consume(tx, challenge, *, binding=BINDING, now=NOW):
    return tx.consume(
        challenge_id=challenge.challenge_id,
        expected_challenge_sha256=timestamp_nonce_challenge_sha256(challenge),
        policy_domain=challenge.policy_domain,
        state_backend_id=challenge.state_backend_id,
        expected_state_generation=challenge.state_generation,
        expected_root_generation=challenge.root_generation,
        expected_physical_trust_context_generation=(
            challenge.physical_trust_context_generation
        ),
        expected_physical_trust_context_sha256=(
            challenge.physical_trust_context_sha256
        ),
        expected_provider_binding_sha256=binding,
        consumed_at_utc=now,
    )


class TestSQLiteTimestampNonceChallengeJournalV1(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "nonce-journal.sqlite3"
        self.journal = SQLiteTimestampNonceChallengeJournalV1(self.path)

    def test_exact_challenge_survives_close_and_reopen(self):
        challenge = _challenge(nested_nonce=1003)
        with self.journal.transaction() as tx:
            issued = tx.issue(challenge, provider_binding_sha256=BINDING)
        self.assertEqual(issued, challenge)

        reopened = SQLiteTimestampNonceChallengeJournalV1(self.path)
        with reopened.transaction() as tx:
            loaded = _read(tx, challenge)
        self.assertEqual(loaded, challenge)
        self.assertEqual(
            timestamp_nonce_challenge_sha256(loaded),
            timestamp_nonce_challenge_sha256(challenge),
        )

    def test_same_snapshot_reissue_returns_original_exact_challenge(self):
        original = _challenge(challenge_id="original", nested_nonce=1003)
        retry_candidate = _challenge(
            challenge_id="discarded-candidate",
            policy_nonce=2001,
            custody_nonce=2002,
            nested_nonce=2003,
            issued_at=NOW + timedelta(seconds=1),
            expires_at=NOW + timedelta(seconds=31),
        )
        with self.journal.transaction() as tx:
            first = tx.issue(original, provider_binding_sha256=BINDING)
        with self.journal.transaction() as tx:
            second = tx.issue(retry_candidate, provider_binding_sha256=BINDING)
        self.assertEqual(first, original)
        self.assertEqual(second, original)
        with self.journal.transaction() as tx:
            self.assertEqual(_read(tx, original), original)

    def test_conflicting_live_challenge_rejects_without_replacing_or_reserving_nonces(self):
        original = _challenge()
        conflicting = _challenge(
            challenge_id="conflicting",
            state_generation=8,
            policy_nonce=3001,
            custody_nonce=3002,
        )
        with self.journal.transaction() as tx:
            tx.issue(original, provider_binding_sha256=BINDING)

        with self.assertRaises(NonceChallengeConflict):
            with self.journal.transaction() as tx:
                tx.issue(conflicting, provider_binding_sha256=BINDING)

        with self.journal.transaction() as tx:
            self.assertEqual(_read(tx, original), original)
            # A rejected candidate must not reserve either of its nonce values.
            available = _challenge(
                challenge_id="other-scope",
                backend="backend-b",
                policy_nonce=3001,
                custody_nonce=3002,
            )
            self.assertEqual(
                tx.issue(available, provider_binding_sha256=BINDING),
                available,
            )

    def test_consumed_nonce_cannot_be_reissued_after_restart(self):
        challenge = _challenge()
        with self.journal.transaction() as tx:
            tx.issue(challenge, provider_binding_sha256=BINDING)
            self.assertEqual(_consume(tx, challenge), challenge)

        reopened = SQLiteTimestampNonceChallengeJournalV1(self.path)
        replay = _challenge(
            challenge_id="replay",
            backend="backend-b",
            policy_nonce=challenge.policy_timestamp_nonce,
            custody_nonce=4002,
        )
        with self.assertRaises(NonceReuseError):
            with reopened.transaction() as tx:
                tx.issue(replay, provider_binding_sha256=BINDING)

        with reopened.transaction() as tx:
            with self.assertRaises(NonceChallengeNotFound):
                _read(tx, replay)

    def test_expired_read_and_consume_reject_without_mutating_pending_record(self):
        challenge = _challenge(expires_at=NOW + timedelta(seconds=2))
        with self.journal.transaction() as tx:
            tx.issue(challenge, provider_binding_sha256=BINDING)

        late = NOW + timedelta(seconds=3)
        with self.assertRaises(NonceChallengeExpired):
            with self.journal.transaction() as tx:
                _read(tx, challenge, now=late)
        with self.assertRaises(NonceChallengeExpired):
            with self.journal.transaction() as tx:
                _consume(tx, challenge, now=late)

        with self.journal.transaction() as tx:
            self.assertEqual(_read(tx, challenge, now=NOW + timedelta(seconds=1)), challenge)

    def test_two_connections_cannot_consume_one_challenge_twice(self):
        challenge = _challenge()
        with self.journal.transaction() as tx:
            tx.issue(challenge, provider_binding_sha256=BINDING)

        def consume_once():
            store = SQLiteTimestampNonceChallengeJournalV1(self.path)
            try:
                with store.transaction() as tx:
                    _consume(tx, challenge)
                return "consumed"
            except NonceChallengeConflict:
                return "conflict"

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(lambda _: consume_once(), range(2)))
        self.assertCountEqual(outcomes, ["consumed", "conflict"])

    def test_transaction_rollback_leaves_no_challenge_or_nonce_reservation(self):
        challenge = _challenge()
        with self.assertRaisesRegex(RuntimeError, "abort provider transaction"):
            with self.journal.transaction() as tx:
                tx.issue(challenge, provider_binding_sha256=BINDING)
                raise RuntimeError("abort provider transaction")

        with self.assertRaises(NonceChallengeNotFound):
            with self.journal.transaction() as tx:
                _read(tx, challenge)

        with self.journal.transaction() as tx:
            self.assertEqual(
                tx.issue(challenge, provider_binding_sha256=BINDING),
                challenge,
            )


    def test_rejected_nonce_reuse_rolls_back_shared_provider_cas_and_journal_changes(self):
        original = _challenge()
        with self.journal.transaction() as tx:
            tx.connection.execute(
                "CREATE TABLE provider_state (id INTEGER PRIMARY KEY, generation INTEGER NOT NULL)"
            )
            tx.connection.execute(
                "INSERT INTO provider_state (id, generation) VALUES (1, 7)"
            )
            tx.issue(original, provider_binding_sha256=BINDING)

        replay = _challenge(
            challenge_id="replay",
            backend="backend-b",
            policy_nonce=original.policy_timestamp_nonce,
            custody_nonce=5002,
        )
        with self.assertRaises(NonceReuseError):
            with self.journal.transaction() as tx:
                tx.connection.execute(
                    "UPDATE provider_state SET generation=8 WHERE id=1"
                )
                tx.issue(replay, provider_binding_sha256=BINDING)

        with self.journal.transaction() as tx:
            generation = tx.connection.execute(
                "SELECT generation FROM provider_state WHERE id=1"
            ).fetchone()[0]
            self.assertEqual(generation, 7)
            self.assertEqual(_read(tx, original), original)
            with self.assertRaises(NonceChallengeNotFound):
                _read(tx, replay)


    def test_unowned_nonempty_sqlite_database_is_rejected_without_claiming_or_mutating_it(self):
        foreign_path = Path(self.temp.name) / "foreign-application.sqlite3"
        with sqlite3.connect(foreign_path) as connection:
            connection.execute(
                "CREATE TABLE application_records (record_id INTEGER PRIMARY KEY, payload TEXT NOT NULL)"
            )
            connection.execute(
                "INSERT INTO application_records (record_id, payload) VALUES (1, 'keep-me')"
            )
            self.assertEqual(
                connection.execute("PRAGMA application_id").fetchone()[0],
                0,
            )
            self.assertEqual(
                connection.execute("PRAGMA user_version").fetchone()[0],
                0,
            )
            self.assertEqual(
                connection.execute("PRAGMA journal_mode").fetchone()[0].lower(),
                "delete",
            )

        with self.assertRaises(NonceChallengeJournalError):
            SQLiteTimestampNonceChallengeJournalV1(foreign_path)

        with sqlite3.connect(foreign_path) as connection:
            self.assertEqual(
                connection.execute(
                    "SELECT payload FROM application_records WHERE record_id=1"
                ).fetchone()[0],
                "keep-me",
            )
            self.assertEqual(connection.execute("PRAGMA application_id").fetchone()[0], 0)
            self.assertEqual(connection.execute("PRAGMA user_version").fetchone()[0], 0)
            self.assertEqual(
                connection.execute("PRAGMA journal_mode").fetchone()[0].lower(),
                "delete",
            )
            tables = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                )
            }
            self.assertEqual(tables, {"application_records"})


    def test_trigger_added_after_open_is_rejected_before_shared_cas_side_effects(self):
        challenge = _challenge()
        with self.journal.transaction() as tx:
            tx.connection.execute(
                "CREATE TABLE provider_state (id INTEGER PRIMARY KEY, generation INTEGER NOT NULL)"
            )
            tx.connection.execute(
                "INSERT INTO provider_state (id, generation) VALUES (1, 7)"
            )
            tx.issue(challenge, provider_binding_sha256=BINDING)

        # Simulate a schema mutation after this journal instance was opened.
        # The trigger makes a successful consume appear to commit while
        # restoring the challenge to PENDING, allowing repeated consumption.
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                """
                CREATE TRIGGER injected_reopen_nonce_challenge
                AFTER UPDATE OF status ON nonce_challenges
                WHEN NEW.status = 'CONSUMED'
                BEGIN
                    UPDATE nonce_challenges
                    SET status = 'PENDING', consumed_at_utc = NULL
                    WHERE challenge_id = NEW.challenge_id;
                END
                """
            )

        with self.assertRaises(NonceChallengeJournalError):
            with self.journal.transaction() as tx:
                # This stands in for provider CAS work that must share the
                # journal transaction and must roll back on schema rejection.
                tx.connection.execute(
                    "UPDATE provider_state SET generation=8 WHERE id=1"
                )
                _consume(tx, challenge)

        with sqlite3.connect(self.path) as connection:
            row = connection.execute(
                "SELECT status, consumed_at_utc FROM nonce_challenges WHERE challenge_id=?",
                (challenge.challenge_id,),
            ).fetchone()
            generation = connection.execute(
                "SELECT generation FROM provider_state WHERE id=1"
            ).fetchone()[0]
            nonce_count = connection.execute(
                "SELECT COUNT(*) FROM nonce_values WHERE challenge_id=?",
                (challenge.challenge_id,),
            ).fetchone()[0]
        self.assertEqual(row, ("PENDING", None))
        self.assertEqual(generation, 7)
        self.assertEqual(nonce_count, 2)


    def test_schema_without_global_nonce_primary_key_is_rejected_before_shared_cas(self):
        first = _challenge(challenge_id="first", backend="backend-a")
        second = _challenge(
            challenge_id="second",
            backend="backend-b",
            state_generation=8,
            policy_nonce=1001,
            custody_nonce=1002,
        )
        with self.journal.transaction() as tx:
            tx.connection.execute(
                "CREATE TABLE provider_state (id INTEGER PRIMARY KEY, generation INTEGER NOT NULL)"
            )
            tx.connection.execute(
                "INSERT INTO provider_state (id, generation) VALUES (1, 7)"
            )
            tx.issue(first, provider_binding_sha256=BINDING)

        # Rebuild the owned nonce ledger without its global PRIMARY KEY.
        # Existing rows remain, but the next transaction can reuse their
        # values unless the journal validates the persisted schema.
        with sqlite3.connect(self.path) as connection:
            connection.execute("PRAGMA foreign_keys=OFF")
            connection.execute(
                """
                CREATE TABLE nonce_values_rebuilt (
                    nonce INTEGER NOT NULL,
                    challenge_id TEXT NOT NULL,
                    nonce_role TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                INSERT INTO nonce_values_rebuilt (nonce, challenge_id, nonce_role)
                SELECT nonce, challenge_id, nonce_role FROM nonce_values
                """
            )
            connection.execute("DROP TABLE nonce_values")
            connection.execute(
                "ALTER TABLE nonce_values_rebuilt RENAME TO nonce_values"
            )

        rejected = False
        try:
            with self.journal.transaction() as tx:
                # This represents provider CAS work sharing the same SQLite
                # transaction; schema rejection must happen before it commits.
                tx.connection.execute(
                    "UPDATE provider_state SET generation=8 WHERE id=1"
                )
                tx.issue(second, provider_binding_sha256=BINDING)
        except NonceChallengeJournalError:
            rejected = True

        with sqlite3.connect(self.path) as connection:
            generation = connection.execute(
                "SELECT generation FROM provider_state WHERE id=1"
            ).fetchone()[0]
            duplicate_nonce_groups = connection.execute(
                """
                SELECT COUNT(*) FROM (
                    SELECT nonce FROM nonce_values
                    GROUP BY nonce HAVING COUNT(*) > 1
                )
                """
            ).fetchone()[0]
            second_challenge_count = connection.execute(
                "SELECT COUNT(*) FROM nonce_challenges WHERE challenge_id='second'"
            ).fetchone()[0]

        self.assertEqual(
            (rejected, generation, duplicate_nonce_groups, second_challenge_count),
            (True, 7, 0, 0),
        )


    def test_v3_four_nonce_challenge_survives_restart_and_reserves_receipt_nonce(self):
        challenge = _challenge(
            nested_nonce=1003,
            receipt_nonce=1004,
        )
        with self.journal.transaction() as tx:
            self.assertEqual(
                tx.issue(challenge, provider_binding_sha256=BINDING),
                challenge,
            )

        reopened = SQLiteTimestampNonceChallengeJournalV1(self.path)
        with reopened.transaction() as tx:
            self.assertEqual(_read(tx, challenge), challenge)
            self.assertEqual(_consume(tx, challenge), challenge)

        replay = _challenge(
            challenge_id="receipt-nonce-replay",
            backend="backend-b",
            policy_nonce=2001,
            custody_nonce=2002,
            nested_nonce=2003,
            receipt_nonce=1004,
        )
        with reopened.transaction() as tx:
            tx.connection.execute(
                "CREATE TABLE provider_state (id INTEGER PRIMARY KEY, generation INTEGER NOT NULL)"
            )
            tx.connection.execute(
                "INSERT INTO provider_state (id, generation) VALUES (1, 7)"
            )

        with self.assertRaises(NonceReuseError):
            with reopened.transaction() as tx:
                # A provider CAS update sharing this transaction must roll back
                # when the fourth nonce is already reserved.
                tx.connection.execute(
                    "UPDATE provider_state SET generation=8 WHERE id=1"
                )
                tx.issue(replay, provider_binding_sha256=BINDING)

        with sqlite3.connect(self.path) as connection:
            generation = connection.execute(
                "SELECT generation FROM provider_state WHERE id=1"
            ).fetchone()[0]
            replay_rows = connection.execute(
                "SELECT COUNT(*) FROM nonce_challenges "
                "WHERE challenge_id='receipt-nonce-replay'"
            ).fetchone()[0]
            receipt_reservations = connection.execute(
                "SELECT COUNT(*) FROM nonce_values WHERE nonce=1004"
            ).fetchone()[0]
        self.assertEqual((generation, replay_rows, receipt_reservations), (7, 0, 1))


    def test_v1_database_migrates_without_losing_challenges_and_adds_receipt_role(self):
        legacy = _challenge(nested_nonce=1003)
        with self.journal.transaction() as tx:
            tx.issue(legacy, provider_binding_sha256=BINDING)

        # Recreate the persisted V1 role constraint while preserving the old rows.
        with sqlite3.connect(self.path) as connection:
            connection.execute("PRAGMA foreign_keys=OFF")
            connection.execute(
                """
                CREATE TABLE nonce_values_legacy (
                    nonce INTEGER PRIMARY KEY CHECK (nonce > 0),
                    challenge_id TEXT NOT NULL
                        REFERENCES nonce_challenges(challenge_id),
                    nonce_role TEXT NOT NULL
                        CHECK (nonce_role IN ('policy', 'custody', 'nested_signature_bundle')),
                    UNIQUE (challenge_id, nonce_role)
                )
                """
            )
            connection.execute(
                """
                INSERT INTO nonce_values_legacy (nonce, challenge_id, nonce_role)
                SELECT nonce, challenge_id, nonce_role FROM nonce_values
                """
            )
            connection.execute("DROP TABLE nonce_values")
            connection.execute(
                "ALTER TABLE nonce_values_legacy RENAME TO nonce_values"
            )
            connection.execute("PRAGMA user_version=1")

        reopened = SQLiteTimestampNonceChallengeJournalV1(self.path)
        v3 = _challenge(
            challenge_id="v3-after-v1-migration",
            backend="backend-b",
            policy_nonce=2001,
            custody_nonce=2002,
            nested_nonce=2003,
            receipt_nonce=2004,
        )
        with reopened.transaction() as tx:
            self.assertEqual(_read(tx, legacy), legacy)
            self.assertEqual(
                tx.issue(v3, provider_binding_sha256=BINDING),
                v3,
            )
            self.assertEqual(_read(tx, v3), v3)
        with reopened.transaction() as tx:
            self.assertEqual(_consume(tx, v3), v3)

        with sqlite3.connect(self.path) as connection:
            self.assertEqual(connection.execute("PRAGMA user_version").fetchone()[0], 2)
            roles = connection.execute(
                "SELECT nonce_role FROM nonce_values "
                "WHERE challenge_id='v3-after-v1-migration' ORDER BY nonce_role"
            ).fetchall()
        self.assertEqual(
            roles,
            [
                ("custody",),
                ("nested_signature_bundle",),
                ("policy",),
                ("receipt",),
            ],
        )


    def test_pending_v2_challenge_is_not_reused_for_v3_request(self):
        legacy = _challenge(nested_nonce=1003)
        v3_candidate = _challenge(
            challenge_id="v3-candidate",
            nested_nonce=1003,
            receipt_nonce=1004,
        )
        with self.journal.transaction() as tx:
            tx.issue(legacy, provider_binding_sha256=BINDING)

        with self.assertRaises(NonceChallengeConflict):
            with self.journal.transaction() as tx:
                tx.issue(v3_candidate, provider_binding_sha256=BINDING)


if __name__ == "__main__":
    unittest.main()
