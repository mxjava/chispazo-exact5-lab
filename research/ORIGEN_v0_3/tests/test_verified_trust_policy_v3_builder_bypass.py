"""Regression for the module-private VerifiedTrustPolicyV3 builder bypass."""
from __future__ import annotations

import unittest

import origen.trust_policy_envelope_v3 as trust_policy_envelope_v3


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
