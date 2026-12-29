"""Research-only durable journal for provider-issued RFC 3161 nonce challenges.

This is a persistence primitive, not a deployment trust provider. A reviewed
provider may use the exposed transaction connection to perform challenge
issuance/consumption and its trust-state CAS in one SQLite transaction.
SQLite durability does not authenticate the database owner, prevent privileged
snapshot rollback/fork, provision roots, authenticate a clock, or verify ledger
and custody evidence. The deployment bootstrap must remain fail-closed.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
from datetime import datetime, timezone

from .timestamp_nonce_challenge_v1 import (
    TimestampNonceChallengeV1,
    copy_timestamp_nonce_challenge,
    timestamp_nonce_challenge_sha256,
)

_SCHEMA_VERSION = 2
_APPLICATION_ID = 0x4F52474E
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,127}\Z")
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")


class NonceChallengeJournalError(RuntimeError):
    """Base class for fail-closed nonce-journal errors."""


class NonceChallengeConflict(NonceChallengeJournalError):
    """A challenge conflicts with current or previously persisted state."""


class NonceChallengeNotFound(NonceChallengeJournalError):
    """No pending challenge matches the requested scope or identifier."""


class NonceChallengeExpired(NonceChallengeJournalError):
    """The challenge is outside its signed issuance/expiry interval."""


class NonceReuseError(NonceChallengeJournalError):
    """A nonce value has appeared in any previously persisted challenge."""


class NonceChallengeJournalCorrupt(NonceChallengeJournalError):
    """Persisted challenge bytes or their indexed fields do not agree."""


def _stamp(value: datetime) -> str:
    return value.isoformat(timespec="microseconds").replace("+00:00", "Z")


def _require_utc(value: object, field: str) -> datetime:
    if type(value) is not datetime or value.tzinfo is not timezone.utc:
        raise ValueError(f"{field} must be an exact normalized UTC datetime")
    return value


def _require_digest(value: object, field: str) -> str:
    if type(value) is not str or not _SHA256.fullmatch(value):
        raise ValueError(f"{field} must be lowercase SHA-256 hex")
    return value


def _require_identifier(value: object, field: str) -> str:
    if type(value) is not str or not _ID.fullmatch(value):
        raise ValueError(f"{field} must be a canonical identifier")
    return value


def _challenge_document(challenge: TimestampNonceChallengeV1) -> dict:
    document = {
        "schema": "origen.timestamp-nonce-challenge.v1",
        "challenge_id": challenge.challenge_id,
        "policy_domain": challenge.policy_domain,
        "state_backend_id": challenge.state_backend_id,
        "policy_timestamp_nonce": challenge.policy_timestamp_nonce,
        "custody_timestamp_nonce": challenge.custody_timestamp_nonce,
        "nested_signature_bundle_timestamp_nonce": (
            challenge.nested_signature_bundle_timestamp_nonce
        ),
        "state_generation": challenge.state_generation,
        "root_generation": challenge.root_generation,
        "physical_trust_context_generation": (
            challenge.physical_trust_context_generation
        ),
        "physical_trust_context_sha256": (
            challenge.physical_trust_context_sha256
        ),
        "issued_at_utc": _stamp(challenge.issued_at_utc),
        "expires_at_utc": _stamp(challenge.expires_at_utc),
    }
    # Keep V1/V2 canonical bytes unchanged; V3 binds its fourth nonce explicitly.
    if challenge.receipt_timestamp_nonce is not None:
        document["receipt_timestamp_nonce"] = challenge.receipt_timestamp_nonce
    return document


def _canonical(document: dict) -> bytes:
    return json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")


def _pairs_no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value: str):
    raise ValueError(f"non-standard JSON constant: {value}")


def _reject_nonce_journal_triggers(connection: sqlite3.Connection) -> None:
    """Reject triggers that can rewrite the journal's nonce or challenge state.

    Check both before connection PRAGMAs and again after BEGIN IMMEDIATE so a
    schema change cannot race the transaction's first state operation. Provider
    CAS tables may still use their own separately reviewed schema.
    """
    rows = connection.execute(
        """
        SELECT name, tbl_name
        FROM sqlite_master
        WHERE type = 'trigger'
          AND lower(tbl_name) IN ('nonce_challenges', 'nonce_values')
        ORDER BY name
        """
    ).fetchall()
    if rows:
        names = ", ".join(f"{row[0]} on {row[1]}" for row in rows)
        raise NonceChallengeJournalError(
            "SQLite nonce-journal tables contain unauthorized triggers: " + names
        )


def _validate_nonce_values_schema(
    connection: sqlite3.Connection,
    *,
    require_receipt_role: bool = True,
) -> None:
    """Require the persisted global one-use nonce key and ownership relation."""
    objects = connection.execute(
        "SELECT type, name FROM sqlite_master WHERE lower(name)='nonce_values'"
    ).fetchall()
    if len(objects) != 1 or objects[0]["type"] != "table" or objects[0]["name"] != "nonce_values":
        raise NonceChallengeJournalError(
            "SQLite nonce_values must be the exact owned table"
        )

    schema_row = connection.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='nonce_values'"
    ).fetchone()
    if schema_row is None or type(schema_row[0]) is not str:
        raise NonceChallengeJournalError("SQLite nonce_values role constraint is unavailable")
    normalized_schema = "".join(schema_row[0].lower().split())
    expected_role_check = (
        "check(nonce_rolein('policy','custody','nested_signature_bundle','receipt'))"
        if require_receipt_role
        else "check(nonce_rolein('policy','custody','nested_signature_bundle'))"
    )
    if expected_role_check not in normalized_schema:
        raise NonceChallengeJournalError(
            "SQLite nonce_values role constraint does not match the journal schema version"
        )

    columns = connection.execute("PRAGMA table_xinfo('nonce_values')").fetchall()
    actual_columns = tuple(
        (
            row["name"],
            str(row["type"]).upper(),
            row["notnull"],
            row["pk"],
            row["hidden"],
        )
        for row in columns
    )
    expected_columns = (
        ("nonce", "INTEGER", 0, 1, 0),
        ("challenge_id", "TEXT", 1, 0, 0),
        ("nonce_role", "TEXT", 1, 0, 0),
    )
    if actual_columns != expected_columns:
        raise NonceChallengeJournalError(
            "SQLite nonce_values columns do not preserve the global nonce primary key"
        )

    indexes = connection.execute("PRAGMA index_list('nonce_values')").fetchall()
    if len(indexes) != 1:
        raise NonceChallengeJournalError(
            "SQLite nonce_values indexes do not match the owned schema"
        )
    index = indexes[0]
    if index["unique"] != 1 or index["origin"] != "u" or index["partial"] != 0:
        raise NonceChallengeJournalError(
            "SQLite nonce_values must preserve its challenge-role unique constraint"
        )
    index_name = str(index["name"])
    quoted_index_name = '"' + index_name.replace('"', '""') + '"'
    index_columns = tuple(
        row["name"]
        for row in connection.execute(
            f"PRAGMA index_info({quoted_index_name})"
        ).fetchall()
    )
    if index_columns != ("challenge_id", "nonce_role"):
        raise NonceChallengeJournalError(
            "SQLite nonce_values challenge-role unique constraint has changed"
        )

    foreign_keys = connection.execute(
        "PRAGMA foreign_key_list('nonce_values')"
    ).fetchall()
    actual_foreign_keys = tuple(
        (
            row["table"],
            row["from"],
            row["to"],
            row["on_update"],
            row["on_delete"],
            row["match"],
        )
        for row in foreign_keys
    )
    expected_foreign_keys = (
        (
            "nonce_challenges",
            "challenge_id",
            "challenge_id",
            "NO ACTION",
            "NO ACTION",
            "NONE",
        ),
    )
    if actual_foreign_keys != expected_foreign_keys:
        raise NonceChallengeJournalError(
            "SQLite nonce_values challenge ownership foreign key has changed"
        )


def _parse_stamp(value: object, field: str) -> datetime:
    if type(value) is not str or not value.endswith("Z"):
        raise ValueError(f"{field} must be canonical UTC text")
    parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    if parsed.tzinfo is not timezone.utc or _stamp(parsed) != value:
        raise ValueError(f"{field} must be canonical microsecond UTC text")
    return parsed


def _decode_challenge(raw: object, expected_sha256: object) -> TimestampNonceChallengeV1:
    try:
        if type(raw) is not bytes or not raw:
            raise ValueError("challenge JSON must be exact non-empty bytes")
        document = json.loads(
            raw.decode("ascii"),
            object_pairs_hook=_pairs_no_duplicates,
            parse_constant=_reject_constant,
        )
        required = {
            "schema",
            "challenge_id",
            "policy_domain",
            "state_backend_id",
            "policy_timestamp_nonce",
            "custody_timestamp_nonce",
            "nested_signature_bundle_timestamp_nonce",
            "state_generation",
            "root_generation",
            "physical_trust_context_generation",
            "physical_trust_context_sha256",
            "issued_at_utc",
            "expires_at_utc",
        }
        if type(document) is not dict:
            raise ValueError("challenge JSON fields mismatch")
        document_fields = set(document)
        if document_fields != required and document_fields != required | {"receipt_timestamp_nonce"}:
            raise ValueError("challenge JSON fields mismatch")
        if document["schema"] != "origen.timestamp-nonce-challenge.v1":
            raise ValueError("challenge JSON schema mismatch")
        if raw != _canonical(document):
            raise ValueError("challenge JSON is not canonical")
        challenge = TimestampNonceChallengeV1(
            challenge_id=document["challenge_id"],
            policy_domain=document["policy_domain"],
            state_backend_id=document["state_backend_id"],
            policy_timestamp_nonce=document["policy_timestamp_nonce"],
            custody_timestamp_nonce=document["custody_timestamp_nonce"],
            nested_signature_bundle_timestamp_nonce=(
                document["nested_signature_bundle_timestamp_nonce"]
            ),
            receipt_timestamp_nonce=document.get("receipt_timestamp_nonce"),
            state_generation=document["state_generation"],
            root_generation=document["root_generation"],
            physical_trust_context_generation=(
                document["physical_trust_context_generation"]
            ),
            physical_trust_context_sha256=(
                document["physical_trust_context_sha256"]
            ),
            issued_at_utc=_parse_stamp(document["issued_at_utc"], "issued_at_utc"),
            expires_at_utc=_parse_stamp(document["expires_at_utc"], "expires_at_utc"),
        )
        if timestamp_nonce_challenge_sha256(challenge) != expected_sha256:
            raise ValueError("challenge digest mismatch")
        return challenge
    except NonceChallengeJournalCorrupt:
        raise
    except Exception as exc:
        raise NonceChallengeJournalCorrupt(
            "persisted timestamp nonce challenge is malformed or changed"
        ) from exc


def _same_snapshot_binding(
    left: TimestampNonceChallengeV1,
    right: TimestampNonceChallengeV1,
) -> bool:
    return (
        left.policy_domain == right.policy_domain
        and left.state_backend_id == right.state_backend_id
        and left.state_generation == right.state_generation
        and left.root_generation == right.root_generation
        and left.physical_trust_context_generation
        == right.physical_trust_context_generation
        and left.physical_trust_context_sha256
        == right.physical_trust_context_sha256
        and (
            left.nested_signature_bundle_timestamp_nonce is None
        ) == (
            right.nested_signature_bundle_timestamp_nonce is None
        )
        and (left.receipt_timestamp_nonce is None)
        == (right.receipt_timestamp_nonce is None)
    )


def _migrate_nonce_values_v1_to_v2(connection: sqlite3.Connection) -> None:
    """Add the V3 receipt role without dropping V1/V2 nonce history."""
    existing = connection.execute(
        "SELECT 1 FROM sqlite_master WHERE name='nonce_values_v2_migration'"
    ).fetchone()
    if existing is not None:
        raise NonceChallengeJournalError(
            "SQLite nonce_values migration object already exists"
        )
    connection.execute(
        """
        CREATE TABLE nonce_values_v2_migration (
            nonce INTEGER PRIMARY KEY CHECK (nonce > 0),
            challenge_id TEXT NOT NULL
                REFERENCES nonce_challenges(challenge_id),
            nonce_role TEXT NOT NULL
                CHECK (nonce_role IN ('policy', 'custody', 'nested_signature_bundle', 'receipt')),
            UNIQUE (challenge_id, nonce_role)
        )
        """
    )
    connection.execute(
        """
        INSERT INTO nonce_values_v2_migration (nonce, challenge_id, nonce_role)
        SELECT nonce, challenge_id, nonce_role FROM nonce_values
        """
    )
    connection.execute("DROP TABLE nonce_values")
    connection.execute(
        "ALTER TABLE nonce_values_v2_migration RENAME TO nonce_values"
    )


class SQLiteTimestampNonceChallengeJournalV1:
    """File-backed WAL journal with a caller-shareable atomic transaction.

    The database path must be persistent and its parent directory must already
    exist. The journal never deletes nonce history: a nonce remains reserved
    after challenge consumption or expiry. A provider must use one transaction
    object for this journal and its own CAS rows.
    """

    def __init__(self, database_path: str | os.PathLike[str]):
        try:
            raw_path = os.fspath(database_path)
        except TypeError as exc:
            raise ValueError("database_path must be a persistent filesystem path") from exc
        if (
            type(raw_path) is not str
            or not raw_path.strip()
            or raw_path == ":memory:"
            or raw_path.startswith("file:")
        ):
            raise ValueError("database_path must identify a persistent non-URI SQLite file")
        path = os.path.abspath(raw_path)
        parent = os.path.dirname(path)
        if not os.path.isdir(parent):
            raise ValueError("database parent directory must already exist")
        self._database_path = path
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self._database_path,
            timeout=5.0,
            isolation_level=None,
        )
        try:
            # Inspect persisted schema before issuing any connection PRAGMAs.
            _reject_nonce_journal_triggers(connection)
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys=ON")
            connection.execute("PRAGMA busy_timeout=5000")
            connection.execute("PRAGMA synchronous=FULL")
            connection.execute("PRAGMA trusted_schema=OFF")
            return connection
        except Exception:
            connection.close()
            raise

    def _initialize(self) -> None:
        connection = self._connect()
        try:
            # Check database ownership before changing persistent journal mode.
            # An unclaimed SQLite file is a valid bootstrap target only when it
            # has no application schema objects and no schema version.
            application_id = connection.execute(
                "PRAGMA application_id"
            ).fetchone()[0]
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            if application_id not in (0, _APPLICATION_ID):
                raise NonceChallengeJournalError(
                    "SQLite file belongs to a different application"
                )
            if version not in (0, 1, _SCHEMA_VERSION):
                raise NonceChallengeJournalError(
                    "unsupported SQLite nonce-journal schema version"
                )
            if application_id == 0:
                if version != 0:
                    raise NonceChallengeJournalError(
                        "SQLite schema version is set without the ORIGEN application ID"
                    )
                existing_objects = connection.execute(
                    """
                    SELECT name FROM sqlite_master
                    WHERE type IN ('table', 'index', 'view', 'trigger')
                      AND name NOT LIKE 'sqlite_%'
                    ORDER BY name
                    """
                ).fetchall()
                if existing_objects:
                    raise NonceChallengeJournalError(
                        "unowned SQLite database is not empty"
                    )

            if application_id == _APPLICATION_ID or version in (1, _SCHEMA_VERSION):
                # Validate the exact legacy/current schema before persistent changes.
                _validate_nonce_values_schema(
                    connection,
                    require_receipt_role=(version >= 2),
                )

            mode = connection.execute("PRAGMA journal_mode=WAL").fetchone()[0]
            if type(mode) is not str or mode.lower() != "wal":
                raise NonceChallengeJournalError(
                    "SQLite WAL mode is required for the durable nonce journal"
                )

            connection.execute("BEGIN IMMEDIATE")
            _reject_nonce_journal_triggers(connection)
            if version == 1:
                _migrate_nonce_values_v1_to_v2(connection)
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS nonce_challenges (
                    challenge_id TEXT PRIMARY KEY,
                    challenge_sha256 TEXT NOT NULL UNIQUE,
                    provider_binding_sha256 TEXT NOT NULL,
                    policy_domain TEXT NOT NULL,
                    state_backend_id TEXT NOT NULL,
                    state_generation INTEGER NOT NULL,
                    root_generation INTEGER NOT NULL,
                    physical_trust_context_generation INTEGER NOT NULL,
                    physical_trust_context_sha256 TEXT NOT NULL,
                    issued_at_utc TEXT NOT NULL,
                    expires_at_utc TEXT NOT NULL,
                    nested_nonce_present INTEGER NOT NULL
                        CHECK (nested_nonce_present IN (0, 1)),
                    challenge_json BLOB NOT NULL,
                    status TEXT NOT NULL
                        CHECK (status IN ('PENDING', 'CONSUMED', 'EXPIRED')),
                    consumed_at_utc TEXT,
                    CHECK (
                        (status = 'CONSUMED') = (consumed_at_utc IS NOT NULL)
                    )
                )
                """
            )
            connection.execute(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS one_pending_challenge_per_scope
                ON nonce_challenges(policy_domain, state_backend_id)
                WHERE status = 'PENDING'
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS nonce_values (
                    nonce INTEGER PRIMARY KEY CHECK (nonce > 0),
                    challenge_id TEXT NOT NULL
                        REFERENCES nonce_challenges(challenge_id),
                    nonce_role TEXT NOT NULL
                        CHECK (nonce_role IN ('policy', 'custody', 'nested_signature_bundle', 'receipt')),
                    UNIQUE (challenge_id, nonce_role)
                )
                """
            )
            _validate_nonce_values_schema(connection)
            connection.execute(f"PRAGMA application_id={_APPLICATION_ID}")
            connection.execute(f"PRAGMA user_version={_SCHEMA_VERSION}")
            connection.commit()

            synchronous = connection.execute("PRAGMA synchronous").fetchone()[0]
            if synchronous != 2:
                raise NonceChallengeJournalError(
                    "SQLite FULL synchronous durability is required"
                )
            check = connection.execute("PRAGMA quick_check").fetchone()[0]
            if check != "ok":
                raise NonceChallengeJournalCorrupt(
                    "SQLite nonce-journal integrity check failed"
                )
        except Exception:
            if connection.in_transaction:
                connection.rollback()
            raise
        finally:
            connection.close()

    def transaction(self) -> "SQLiteTimestampNonceChallengeTransactionV1":
        return SQLiteTimestampNonceChallengeTransactionV1(self)


class SQLiteTimestampNonceChallengeTransactionV1:
    """One BEGIN IMMEDIATE transaction shared by journal operations and provider CAS."""

    def __init__(self, journal: SQLiteTimestampNonceChallengeJournalV1):
        self._journal = journal
        self._connection: sqlite3.Connection | None = None

    def __enter__(self) -> "SQLiteTimestampNonceChallengeTransactionV1":
        if self._connection is not None:
            raise RuntimeError("nonce-journal transaction is already active")
        connection = self._journal._connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            _reject_nonce_journal_triggers(connection)
            _validate_nonce_values_schema(connection)
        except Exception:
            if connection.in_transaction:
                connection.rollback()
            connection.close()
            raise
        self._connection = connection
        return self

    def __exit__(self, exc_type, exc, traceback) -> bool:
        connection = self._connection
        if connection is None:
            return False
        self._connection = None
        try:
            if exc_type is None:
                try:
                    _reject_nonce_journal_triggers(connection)
                    _validate_nonce_values_schema(connection)
                    connection.commit()
                except Exception:
                    connection.rollback()
                    raise
            else:
                connection.rollback()
        finally:
            connection.close()
        return False

    @property
    def connection(self) -> sqlite3.Connection:
        """The active connection for provider CAS rows in this same transaction."""
        if self._connection is None:
            raise RuntimeError("nonce-journal transaction is not active")
        return self._connection

    def _load_row(self, row: sqlite3.Row) -> TimestampNonceChallengeV1:
        challenge = _decode_challenge(row["challenge_json"], row["challenge_sha256"])
        expected = {
            "challenge_id": challenge.challenge_id,
            "policy_domain": challenge.policy_domain,
            "state_backend_id": challenge.state_backend_id,
            "state_generation": challenge.state_generation,
            "root_generation": challenge.root_generation,
            "physical_trust_context_generation": (
                challenge.physical_trust_context_generation
            ),
            "physical_trust_context_sha256": (
                challenge.physical_trust_context_sha256
            ),
            "issued_at_utc": _stamp(challenge.issued_at_utc),
            "expires_at_utc": _stamp(challenge.expires_at_utc),
            "nested_nonce_present": int(
                challenge.nested_signature_bundle_timestamp_nonce is not None
            ),
        }
        if any(row[key] != value for key, value in expected.items()):
            raise NonceChallengeJournalCorrupt(
                "SQLite challenge index columns disagree with exact challenge bytes"
            )
        _require_digest(
            row["provider_binding_sha256"],
            "persisted provider_binding_sha256",
        )
        return challenge

    def _require_binding(
        self,
        challenge: TimestampNonceChallengeV1,
        *,
        policy_domain: object,
        state_backend_id: object,
        expected_state_generation: object,
        expected_root_generation: object,
        expected_physical_trust_context_generation: object,
        expected_physical_trust_context_sha256: object,
        expected_provider_binding_sha256: object,
    ) -> None:
        _require_identifier(policy_domain, "policy_domain")
        _require_identifier(state_backend_id, "state_backend_id")
        _require_digest(
            expected_physical_trust_context_sha256,
            "expected_physical_trust_context_sha256",
        )
        _require_digest(
            expected_provider_binding_sha256,
            "expected_provider_binding_sha256",
        )
        for value, field, minimum in (
            (expected_state_generation, "expected_state_generation", 0),
            (expected_root_generation, "expected_root_generation", 1),
            (
                expected_physical_trust_context_generation,
                "expected_physical_trust_context_generation",
                1,
            ),
        ):
            if type(value) is not int or not minimum <= value <= (1 << 63) - 1:
                raise ValueError(f"{field} must be an exact bounded integer")
        if (
            challenge.policy_domain != policy_domain
            or challenge.state_backend_id != state_backend_id
            or challenge.state_generation != expected_state_generation
            or challenge.root_generation != expected_root_generation
            or challenge.physical_trust_context_generation
            != expected_physical_trust_context_generation
            or challenge.physical_trust_context_sha256
            != expected_physical_trust_context_sha256
        ):
            raise NonceChallengeConflict(
                "persisted nonce challenge is bound to a different provider snapshot"
            )

    def issue(
        self,
        challenge: TimestampNonceChallengeV1,
        *,
        provider_binding_sha256: str,
    ) -> TimestampNonceChallengeV1:
        connection = self.connection
        _reject_nonce_journal_triggers(connection)
        _validate_nonce_values_schema(connection)
        copied = copy_timestamp_nonce_challenge(challenge)
        binding = _require_digest(
            provider_binding_sha256,
            "provider_binding_sha256",
        )
        raw = _canonical(_challenge_document(copied))
        digest = timestamp_nonce_challenge_sha256(copied)
        savepoint = "issue_timestamp_nonce_challenge"
        connection.execute(f"SAVEPOINT {savepoint}")
        try:
            pending = connection.execute(
                """
                SELECT * FROM nonce_challenges
                WHERE policy_domain=? AND state_backend_id=? AND status='PENDING'
                """,
                (copied.policy_domain, copied.state_backend_id),
            ).fetchone()
            if pending is not None:
                existing = self._load_row(pending)
                if copied.issued_at_utc < existing.issued_at_utc:
                    raise NonceChallengeConflict(
                        "nonce challenge issuance time moved backwards"
                    )
                if copied.issued_at_utc < existing.expires_at_utc:
                    if (
                        _same_snapshot_binding(existing, copied)
                        and pending["provider_binding_sha256"] == binding
                    ):
                        connection.execute(f"RELEASE SAVEPOINT {savepoint}")
                        return existing
                    raise NonceChallengeConflict(
                        "a different live nonce challenge already exists for this provider scope"
                    )
                connection.execute(
                    """
                    UPDATE nonce_challenges SET status='EXPIRED'
                    WHERE challenge_id=? AND status='PENDING'
                    """,
                    (existing.challenge_id,),
                )

            if connection.execute(
                "SELECT 1 FROM nonce_challenges WHERE challenge_id=?",
                (copied.challenge_id,),
            ).fetchone() is not None:
                raise NonceChallengeConflict(
                    "nonce challenge ID has already been persisted"
                )

            connection.execute(
                """
                INSERT INTO nonce_challenges (
                    challenge_id, challenge_sha256, provider_binding_sha256,
                    policy_domain, state_backend_id, state_generation,
                    root_generation, physical_trust_context_generation,
                    physical_trust_context_sha256, issued_at_utc, expires_at_utc,
                    nested_nonce_present, challenge_json, status, consumed_at_utc
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDING', NULL)
                """,
                (
                    copied.challenge_id,
                    digest,
                    binding,
                    copied.policy_domain,
                    copied.state_backend_id,
                    copied.state_generation,
                    copied.root_generation,
                    copied.physical_trust_context_generation,
                    copied.physical_trust_context_sha256,
                    _stamp(copied.issued_at_utc),
                    _stamp(copied.expires_at_utc),
                    int(copied.nested_signature_bundle_timestamp_nonce is not None),
                    raw,
                ),
            )
            nonce_values = [
                ("policy", copied.policy_timestamp_nonce),
                ("custody", copied.custody_timestamp_nonce),
            ]
            if copied.nested_signature_bundle_timestamp_nonce is not None:
                nonce_values.append(
                    (
                        "nested_signature_bundle",
                        copied.nested_signature_bundle_timestamp_nonce,
                    )
                )
            if copied.receipt_timestamp_nonce is not None:
                nonce_values.append(("receipt", copied.receipt_timestamp_nonce))
            connection.executemany(
                """
                INSERT INTO nonce_values (nonce, challenge_id, nonce_role)
                VALUES (?, ?, ?)
                """,
                [
                    (nonce, copied.challenge_id, role)
                    for role, nonce in nonce_values
                ],
            )
            connection.execute(f"RELEASE SAVEPOINT {savepoint}")
            return copied
        except sqlite3.IntegrityError as exc:
            connection.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
            connection.execute(f"RELEASE SAVEPOINT {savepoint}")
            if "nonce_values.nonce" in str(exc):
                raise NonceReuseError(
                    "timestamp nonce was already issued or consumed"
                ) from exc
            raise NonceChallengeConflict(
                "nonce challenge conflicts with persistent journal state"
            ) from exc
        except Exception:
            connection.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
            connection.execute(f"RELEASE SAVEPOINT {savepoint}")
            raise

    def read(
        self,
        *,
        policy_domain: str,
        state_backend_id: str,
        expected_state_generation: int,
        expected_root_generation: int,
        expected_physical_trust_context_generation: int,
        expected_physical_trust_context_sha256: str,
        expected_provider_binding_sha256: str,
        now_utc: datetime,
    ) -> TimestampNonceChallengeV1:
        connection = self.connection
        _reject_nonce_journal_triggers(connection)
        _validate_nonce_values_schema(connection)
        now = _require_utc(now_utc, "now_utc")
        _require_identifier(policy_domain, "policy_domain")
        _require_identifier(state_backend_id, "state_backend_id")
        row = connection.execute(
            """
            SELECT * FROM nonce_challenges
            WHERE policy_domain=? AND state_backend_id=? AND status='PENDING'
            """,
            (policy_domain, state_backend_id),
        ).fetchone()
        if row is None:
            raise NonceChallengeNotFound(
                "no pending timestamp nonce challenge exists for this provider scope"
            )
        challenge = self._load_row(row)
        self._require_binding(
            challenge,
            policy_domain=policy_domain,
            state_backend_id=state_backend_id,
            expected_state_generation=expected_state_generation,
            expected_root_generation=expected_root_generation,
            expected_physical_trust_context_generation=(
                expected_physical_trust_context_generation
            ),
            expected_physical_trust_context_sha256=(
                expected_physical_trust_context_sha256
            ),
            expected_provider_binding_sha256=expected_provider_binding_sha256,
        )
        if row["provider_binding_sha256"] != expected_provider_binding_sha256:
            raise NonceChallengeConflict(
                "nonce challenge provider binding digest changed"
            )
        if now < challenge.issued_at_utc:
            raise NonceChallengeConflict(
                "nonce challenge is not yet valid at the supplied trusted time"
            )
        if now >= challenge.expires_at_utc:
            raise NonceChallengeExpired("timestamp nonce challenge has expired")
        return challenge

    def consume(
        self,
        *,
        challenge_id: str,
        expected_challenge_sha256: str,
        policy_domain: str,
        state_backend_id: str,
        expected_state_generation: int,
        expected_root_generation: int,
        expected_physical_trust_context_generation: int,
        expected_physical_trust_context_sha256: str,
        expected_provider_binding_sha256: str,
        consumed_at_utc: datetime,
    ) -> TimestampNonceChallengeV1:
        connection = self.connection
        _reject_nonce_journal_triggers(connection)
        _validate_nonce_values_schema(connection)
        _require_identifier(challenge_id, "challenge_id")
        expected_digest = _require_digest(
            expected_challenge_sha256,
            "expected_challenge_sha256",
        )
        consumed_at = _require_utc(consumed_at_utc, "consumed_at_utc")
        row = connection.execute(
            "SELECT * FROM nonce_challenges WHERE challenge_id=?",
            (challenge_id,),
        ).fetchone()
        if row is None:
            raise NonceChallengeNotFound("timestamp nonce challenge does not exist")
        challenge = self._load_row(row)
        if row["status"] != "PENDING":
            raise NonceChallengeConflict(
                "timestamp nonce challenge is not pending"
            )
        if row["challenge_sha256"] != expected_digest:
            raise NonceChallengeConflict(
                "timestamp nonce challenge digest does not match persisted bytes"
            )
        self._require_binding(
            challenge,
            policy_domain=policy_domain,
            state_backend_id=state_backend_id,
            expected_state_generation=expected_state_generation,
            expected_root_generation=expected_root_generation,
            expected_physical_trust_context_generation=(
                expected_physical_trust_context_generation
            ),
            expected_physical_trust_context_sha256=(
                expected_physical_trust_context_sha256
            ),
            expected_provider_binding_sha256=expected_provider_binding_sha256,
        )
        if row["provider_binding_sha256"] != expected_provider_binding_sha256:
            raise NonceChallengeConflict(
                "nonce challenge provider binding digest changed"
            )
        if consumed_at < challenge.issued_at_utc:
            raise NonceChallengeConflict(
                "nonce challenge cannot be consumed before its issuance time"
            )
        if consumed_at >= challenge.expires_at_utc:
            raise NonceChallengeExpired(
                "timestamp nonce challenge expired before consumption"
            )
        cursor = connection.execute(
            """
            UPDATE nonce_challenges
            SET status='CONSUMED', consumed_at_utc=?
            WHERE challenge_id=? AND status='PENDING'
              AND challenge_sha256=? AND provider_binding_sha256=?
            """,
            (
                _stamp(consumed_at),
                challenge_id,
                expected_digest,
                expected_provider_binding_sha256,
            ),
        )
        if cursor.rowcount != 1:
            raise NonceChallengeConflict(
                "timestamp nonce challenge was concurrently consumed or changed"
            )
        return challenge
