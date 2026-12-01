"""Contract regressions for receipt-inclusive V3 provider CAS."""
from __future__ import annotations

import dataclasses
import unittest
from datetime import datetime, timezone
from typing import get_args, get_type_hints

from origen.deployment_trust_provider_v1 import (
    DeploymentTrustProvider,
    ExternalEvidenceAdvanceV3,
)
from origen.timestamp_nonce_challenge_v1 import (
    TimestampNonceChallengeV1,
    copy_timestamp_nonce_challenge,
    timestamp_nonce_challenge_sha256,
)


class DeploymentTrustProviderV3ContractTests(unittest.TestCase):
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
        challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-v3-receipt-challenge",
            policy_domain="origen.chispazo.classic.provenance",
            state_backend_id="synthetic-cas-store",
            policy_timestamp_nonce=701,
            custody_timestamp_nonce=702,
            state_generation=7,
            root_generation=1,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="a" * 64,
            issued_at_utc=datetime(2026, 11, 23, 2, 59, 0, tzinfo=timezone.utc),
            expires_at_utc=datetime(2026, 11, 23, 3, 0, 0, tzinfo=timezone.utc),
            nested_signature_bundle_timestamp_nonce=703,
            receipt_timestamp_nonce=704,
        )
        copied = copy_timestamp_nonce_challenge(challenge)
        self.assertEqual(copied.receipt_timestamp_nonce, 704)
        self.assertEqual(
            timestamp_nonce_challenge_sha256(copied),
            timestamp_nonce_challenge_sha256(challenge),
        )

    def test_challenge_rejects_receipt_nonce_reuse_with_nested_nonce(self):
        with self.assertRaisesRegex(ValueError, "all present timestamp challenge nonces must be distinct"):
            TimestampNonceChallengeV1(
                challenge_id="synthetic-v3-receipt-challenge-duplicate",
                policy_domain="origen.chispazo.classic.provenance",
                state_backend_id="synthetic-cas-store",
                policy_timestamp_nonce=711,
                custody_timestamp_nonce=712,
                state_generation=7,
                root_generation=1,
                physical_trust_context_generation=1,
                physical_trust_context_sha256="b" * 64,
                issued_at_utc=datetime(2026, 11, 23, 2, 59, 0, tzinfo=timezone.utc),
                expires_at_utc=datetime(2026, 11, 23, 3, 0, 0, tzinfo=timezone.utc),
                nested_signature_bundle_timestamp_nonce=713,
                receipt_timestamp_nonce=713,
            )


if __name__ == "__main__":
    unittest.main()
