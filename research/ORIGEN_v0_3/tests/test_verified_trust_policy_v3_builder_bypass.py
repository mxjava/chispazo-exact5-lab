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
import origen.trust_policy_envelope_v3 as trust_policy_envelope_v3
from origen.trust_verifier_v1 import verify_receipt_attestation
from test_trust_verifier_v1 import NOW, policy as receipt_policy, signed_receipt


class TestVerifiedTrustPolicyV3BuilderBypass(unittest.TestCase):
    def test_module_does_not_expose_a_caller_callable_verified_policy_builder(self):
        self.assertFalse(
            callable(
                getattr(
                    trust_policy_envelope_v3,
                    "_build_verified_trust_policy_v3",
                    None,
                )
            )
        )


if __name__ == "__main__":
    unittest.main()
