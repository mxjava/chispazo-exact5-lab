"""Regression for the module-private VerifiedTrustPolicyV3 builder bypass."""
from __future__ import annotations

import unittest
from datetime import datetime, timezone

from origen.physical_evidence_verifier_v2 import CLASSIC_PHYSICAL_POLICY_DOMAIN
from origen.receipt_policy_integration_v3 import (
    RECEIPT_ATTESTATION_ARTIFACT_TYPE,
    RECEIPT_ATTESTER_ROLE,
    verify_receipt_role_authorization_v3,
)
from origen.trust_policy_envelope_v3 import _build_verified_trust_policy_v3
from origen.trust_verifier_v1 import verify_receipt_attestation
from test_trust_verifier_v1 import NOW, policy as receipt_policy, signed_receipt


class TestVerifiedTrustPolicyV3BuilderBypass(unittest.TestCase):
    def test_importable_private_builder_cannot_authorize_a_real_receipt(self):
        receipt_bytes, receipt_public_key, _ = signed_receipt()
        receipt = verify_receipt_attestation(
            receipt_bytes,
            receipt_policy(receipt_public_key),
            verification_time=NOW,
        )

        # This helper is underscore-prefixed but importable by ordinary caller
        # code. It currently stamps the same marker as the signed verifier.
        fabricated = _build_verified_trust_policy_v3(
            policy=receipt_policy(b"p" * 32),
            policy_domain=CLASSIC_PHYSICAL_POLICY_DOMAIN,
            policy_sequence=7,
            root_key_id="caller-chosen-root",
            envelope_sha256="a" * 64,
            issued_at_utc=datetime(2026, 11, 22, tzinfo=timezone.utc),
            not_before_utc=datetime(2026, 11, 22, tzinfo=timezone.utc),
            expires_at_utc=datetime(2026, 12, 1, tzinfo=timezone.utc),
            key_authorizations=((
                "independent-verifier",
                "verifier-key-1",
                RECEIPT_ATTESTER_ROLE,
                (RECEIPT_ATTESTATION_ARTIFACT_TYPE,),
            ),),
        )

        with self.assertRaisesRegex(
            ValueError,
            "not cryptographically bound to a verified signed policy envelope",
        ):
            verify_receipt_role_authorization_v3(fabricated, receipt)


if __name__ == "__main__":
    unittest.main()
