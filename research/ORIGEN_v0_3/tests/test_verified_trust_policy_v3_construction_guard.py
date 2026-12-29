"""Adversarial construction tests for VerifiedTrustPolicyV3.

The receipt signature is real synthetic Ed25519. Only the policy result is
forged to test that a public "verified" result cannot be fabricated.
"""
from __future__ import annotations

import unittest
from datetime import datetime, timezone

from origen.physical_evidence_verifier_v2 import CLASSIC_PHYSICAL_POLICY_DOMAIN
from origen.receipt_policy_integration_v3 import (
    RECEIPT_ATTESTATION_ARTIFACT_TYPE,
    RECEIPT_ATTESTER_ROLE,
    verify_receipt_role_authorization_v3,
)
from origen.trust_policy_envelope_v3 import VerifiedTrustPolicyV3
from origen.trust_verifier_v1 import verify_receipt_attestation
from test_trust_verifier_v1 import policy as receipt_policy, signed_receipt


NOW = datetime(2026, 11, 23, 4, 0, tzinfo=timezone.utc)
NOT_BEFORE = datetime(2026, 11, 22, 0, 0, tzinfo=timezone.utc)
EXPIRES = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)


class TestVerifiedTrustPolicyV3ConstructionGuard(unittest.TestCase):
    def _verified_receipt(self):
        raw, public_bytes, _ = signed_receipt()
        receipt = verify_receipt_attestation(
            raw,
            receipt_policy(public_bytes),
            verification_time=NOW,
        )
        return receipt

    def _forged_policy(self):
        return VerifiedTrustPolicyV3(
            policy=receipt_policy(b"p" * 32),
            policy_domain=CLASSIC_PHYSICAL_POLICY_DOMAIN,
            policy_sequence=7,
            root_key_id="synthetic-root",
            envelope_sha256="a" * 64,
            issued_at_utc=NOT_BEFORE,
            not_before_utc=NOT_BEFORE,
            expires_at_utc=EXPIRES,
            key_authorizations=(
                (
                    "independent-verifier",
                    "verifier-key-1",
                    RECEIPT_ATTESTER_ROLE,
                    (RECEIPT_ATTESTATION_ARTIFACT_TYPE,),
                ),
            ),
        )

    def test_public_initializer_cannot_fabricate_verified_policy(self):
        with self.assertRaisesRegex(
            TypeError,
            "created only by verify_signed_trust_policy_v3",
        ):
            self._forged_policy()

    def test_unmarked_object_cannot_authorize_real_ed25519_receipt(self):
        receipt = self._verified_receipt()
        forged = object.__new__(VerifiedTrustPolicyV3)
        object.__setattr__(forged, "policy", receipt_policy(b"p" * 32))
        object.__setattr__(forged, "policy_domain", CLASSIC_PHYSICAL_POLICY_DOMAIN)
        object.__setattr__(forged, "policy_sequence", 7)
        object.__setattr__(forged, "root_key_id", "synthetic-root")
        object.__setattr__(forged, "envelope_sha256", "a" * 64)
        object.__setattr__(forged, "issued_at_utc", NOT_BEFORE)
        object.__setattr__(forged, "not_before_utc", NOT_BEFORE)
        object.__setattr__(forged, "expires_at_utc", EXPIRES)
        object.__setattr__(
            forged,
            "key_authorizations",
            ((
                "independent-verifier",
                "verifier-key-1",
                RECEIPT_ATTESTER_ROLE,
                (RECEIPT_ATTESTATION_ARTIFACT_TYPE,),
            ),),
        )

        with self.assertRaisesRegex(
            ValueError,
            "not created by verify_signed_trust_policy_v3",
        ):
            verify_receipt_role_authorization_v3(forged, receipt)


if __name__ == "__main__":
    unittest.main()
