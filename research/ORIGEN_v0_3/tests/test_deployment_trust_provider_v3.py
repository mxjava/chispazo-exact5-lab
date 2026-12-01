"""Contract regressions for receipt-inclusive V3 provider CAS."""
from __future__ import annotations

import dataclasses
import hashlib
import unittest
from dataclasses import replace
from datetime import datetime, timezone
from typing import get_args, get_type_hints
from unittest.mock import patch

from origen.deployment_trust_provider_v1 import (
    CLASSIC_POLICY_DOMAIN,
    DeploymentTrustProvider,
    ExternalEvidenceAdvanceV3,
    ExternalEvidenceWatermarkV1,
    TrustStateOutcome,
    _accepted_external_evidence_watermark_sha256,
    _clock_sample_sha256,
    _trust_configuration_sha256,
    issue_timestamp_nonce_challenge,
    _inspect_receipt_with_deployment_trust_provider_snapshot,
)
from origen.timestamp_nonce_challenge_v1 import (
    TimestampNonceChallengeV1,
    copy_timestamp_nonce_challenge,
    timestamp_nonce_challenge_sha256,
)
from test_deployment_trust_provider_v1 import (
    TestDeploymentTrustProviderV1,
    POLICY_SEQUENCE,
    NOW,
    compute_timestamp_nonce_challenge_sha256,
)


def _v3_advance(fixture, *, nested_nonce=803, receipt_nonce=804):
    value = object.__new__(ExternalEvidenceAdvanceV3)
    object.__setattr__(value, "raw_policy_envelope_bytes", fixture.policy_bytes)
    object.__setattr__(value, "raw_receipt_bytes", fixture.receipt_bytes)
    object.__setattr__(value, "nested_signature_bundle_timestamp_nonce", nested_nonce)
    object.__setattr__(value, "receipt_timestamp_nonce", receipt_nonce)
    return value


def _challenge(snapshot, *, nested_nonce=803, receipt_nonce=804):
    return TimestampNonceChallengeV1(
        challenge_id="synthetic-v3-provider-challenge",
        policy_domain=CLASSIC_POLICY_DOMAIN,
        state_backend_id=snapshot.state_backend_id,
        policy_timestamp_nonce=801,
        custody_timestamp_nonce=802,
        state_generation=snapshot.state_generation,
        root_generation=snapshot.root_generation,
        physical_trust_context_generation=snapshot.physical_trust_context_generation,
        physical_trust_context_sha256=snapshot.physical_trust_context_sha256,
        issued_at_utc=NOW.replace(microsecond=0) - __import__("datetime").timedelta(seconds=1),
        expires_at_utc=NOW.replace(microsecond=0) + __import__("datetime").timedelta(seconds=10),
        nested_signature_bundle_timestamp_nonce=nested_nonce,
        receipt_timestamp_nonce=receipt_nonce,
    )


class DeploymentTrustProviderV3ContractTests(unittest.TestCase):
    def setUp(self):
        self.fixture = TestDeploymentTrustProviderV1()
        self.fixture.setUp()
        base = replace(
            self.fixture.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.snapshot = self.fixture.with_signed_sample(base)
        self.provider = self.fixture.provider
        self.provider.snapshot = self.snapshot

    def test_v3_advance_carries_every_receipt_append_byte_string(self):
        names = {field.name for field in dataclasses.fields(ExternalEvidenceAdvanceV3)}
        self.assertTrue(
            {
                "raw_receipt_timestamp_bundle_bytes",
                "raw_receipt_timestamp_token_der",
                "raw_receipt_ledger_entry_bytes",
                "raw_receipt_inclusion_proof_bytes",
                "receipt_timestamp_nonce",
            }.issubset(names)
        )

    def test_provider_cas_type_contract_includes_v3_exact_advance(self):
        annotation = get_type_hints(DeploymentTrustProvider.compare_and_advance)[
            "external_evidence_advance"
        ]
        self.assertIn(ExternalEvidenceAdvanceV3, get_args(annotation))

    def test_challenge_copies_and_hashes_distinct_receipt_timestamp_nonce(self):
        challenge = _challenge(self.snapshot)
        copied = copy_timestamp_nonce_challenge(challenge)
        self.assertEqual(copied.receipt_timestamp_nonce, 804)
        self.assertEqual(
            timestamp_nonce_challenge_sha256(copied),
            timestamp_nonce_challenge_sha256(challenge),
        )

    def test_challenge_rejects_receipt_nonce_reuse_with_nested_nonce(self):
        with self.assertRaisesRegex(ValueError, "all present timestamp challenge nonces must be distinct"):
            _challenge(self.snapshot, nested_nonce=813, receipt_nonce=813)

    def test_public_provider_challenge_issues_four_distinct_nonces_for_v3(self):
        with patch(
            "origen.deployment_trust_provider_bootstrap._load_deployment_trust_provider",
            return_value=self.provider,
        ):
            challenge = issue_timestamp_nonce_challenge(
                include_nested_signature_bundle_timestamp_nonce=True,
                include_receipt_timestamp_nonce=True,
            )
        values = {
            challenge.policy_timestamp_nonce,
            challenge.custody_timestamp_nonce,
            challenge.nested_signature_bundle_timestamp_nonce,
            challenge.receipt_timestamp_nonce,
        }
        self.assertEqual(len(values), 4)
        self.assertNotIn(None, values)
        self.assertEqual(challenge, self.provider.pending_timestamp_nonce_challenge)

    def test_v3_receipt_nonce_mismatch_rejects_before_provider_cas_without_side_effects(self):
        challenge = _challenge(self.snapshot, nested_nonce=823, receipt_nonce=824)
        self.provider.pending_timestamp_nonce_challenge = challenge
        advance = _v3_advance(self.fixture, nested_nonce=823, receipt_nonce=825)
        commit_calls = []
        self.provider.compare_and_advance = lambda **kwargs: commit_calls.append(kwargs)

        with (
            patch(
                "origen.deployment_trust_provider_v1._external_evidence_advance_copy",
                return_value=advance,
            ),
            patch(
                "origen.deployment_trust_provider_v1._validated_external_evidence_watermark",
                return_value=None,
            ),
            self.assertRaisesRegex(ValueError, "V2/V3 timestamp nonce or provider challenge binding is invalid"),
        ):
            _inspect_receipt_with_deployment_trust_provider_snapshot(
                self.fixture.receipt_bytes,
                self.fixture.policy_bytes,
                provider=self.provider,
                provider_snapshot=self.snapshot,
                external_evidence_advance=advance,
            )

        self.assertEqual(commit_calls, [])
        self.assertEqual(self.provider.snapshot.state_generation, self.snapshot.state_generation)
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(self.provider.consumed_timestamp_nonce_values, set())

    def test_v3_provider_cas_consumes_all_four_nonces_atomically(self):
        challenge = _challenge(self.snapshot, nested_nonce=833, receipt_nonce=834)
        self.provider.pending_timestamp_nonce_challenge = challenge
        advance = _v3_advance(self.fixture, nested_nonce=833, receipt_nonce=834)
        next_watermark = ExternalEvidenceWatermarkV1(
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            log_id="synthetic-log",
            log_key_id="synthetic-log-key",
            log_public_key_sha256="a" * 64,
            ledger_tree_size=1,
            ledger_root_sha256="b" * 64,
            ledger_checkpoint_sha256="c" * 64,
            registry_id="synthetic-registry",
            registry_root_key_id="synthetic-registry-root",
            registry_root_public_key_sha256="d" * 64,
            registry_sequence=1,
            registry_sha256="e" * 64,
        )
        with patch(
            "test_deployment_trust_provider_v1._validated_external_evidence_watermark",
            return_value=next_watermark,
        ):
            result = self.provider.compare_and_advance(
                expected_state_generation=self.snapshot.state_generation,
                expected_trust_configuration_sha256=_trust_configuration_sha256(self.snapshot),
                expected_clock_sample_sha256=_clock_sample_sha256(self.snapshot),
                policy_domain=CLASSIC_POLICY_DOMAIN,
                root_key_id=self.snapshot.root_key_id,
                root_generation=self.snapshot.root_generation,
                policy_sequence=POLICY_SEQUENCE,
                policy_envelope_sha256=hashlib.sha256(self.fixture.policy_bytes).hexdigest(),
                raw_policy_envelope_bytes=self.fixture.policy_bytes,
                raw_receipt_bytes=self.fixture.receipt_bytes,
                expected_external_evidence_watermark_sha256=(
                    _accepted_external_evidence_watermark_sha256(None)
                ),
                external_evidence_advance=advance,
                timestamp_nonce_challenge_id=challenge.challenge_id,
                timestamp_nonce_challenge_sha256=compute_timestamp_nonce_challenge_sha256(
                    challenge
                ),
            )

        self.assertIs(result.outcome, TrustStateOutcome.ADVANCED)
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_challenge_ids,
            {challenge.challenge_id},
        )
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_values,
            {831, 832, 833, 834},
        )
        self.assertEqual(self.provider.snapshot.state_generation, self.snapshot.state_generation + 1)


if __name__ == "__main__":
    unittest.main()
