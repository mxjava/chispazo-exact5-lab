import math
from fractions import Fraction
import unittest
from itertools import combinations

from origen.pmf import (UNIVERSE_SIZE, bind_exact5_pmf_to_target, validate_exact5_pmf_structure, verify_exact5_pmf_binding)

OUTCOMES = list(combinations(range(1, 29), 5))

class FormatChangingInt(int):
    """Adversarial int subtype that can redefine canonical serialization."""

    def __format__(self, format_spec):
        return "99"


def uniform_entries():
    p = 1.0 / UNIVERSE_SIZE
    return [(outcome, p) for outcome in OUTCOMES]


class TestExact5PMFStructure(unittest.TestCase):
    def test_complete_uniform_pmf_is_structurally_valid_but_unauthenticated(self):
        result = validate_exact5_pmf_structure(uniform_entries())
        self.assertEqual(result["outcome_count"], 98280)
        self.assertAlmostEqual(result["probability_mass"], 1.0, places=12)
        self.assertEqual(result["verification_scope"], "STRUCTURAL_ONLY_UNAUTHENTICATED")
        self.assertFalse(result["statistical_inputs_authenticated"])
        self.assertFalse(result["evidence_gates_authenticated"])
        self.assertFalse(result["independent_custody_verified"])
        self.assertFalse(result["edge_certified"])
        self.assertFalse(result["promotion_authorized"])

    def test_canonical_digest_is_order_independent(self):
        rows = uniform_entries()
        forward = validate_exact5_pmf_structure(rows)
        reverse = validate_exact5_pmf_structure(reversed(rows))
        self.assertEqual(forward["canonical_sha256"], reverse["canonical_sha256"])

    def test_missing_outcome_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "exactly_98280"):
            validate_exact5_pmf_structure(uniform_entries()[:-1])

    def test_duplicate_outcome_is_rejected(self):
        rows = uniform_entries()
        rows[-1] = rows[0]
        with self.assertRaisesRegex(ValueError, "duplicate_outcome"):
            validate_exact5_pmf_structure(rows)

    def test_nan_probability_is_rejected(self):
        rows = uniform_entries()
        rows[0] = (rows[0][0], math.nan)
        with self.assertRaisesRegex(ValueError, "finite"):
            validate_exact5_pmf_structure(rows)

    def test_infinite_probability_is_rejected(self):
        rows = uniform_entries()
        rows[0] = (rows[0][0], math.inf)
        with self.assertRaisesRegex(ValueError, "finite"):
            validate_exact5_pmf_structure(rows)

    def test_negative_probability_is_rejected(self):
        rows = uniform_entries()
        rows[0] = (rows[0][0], -1.0)
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            validate_exact5_pmf_structure(rows)

    def test_non_normalized_mass_is_rejected(self):
        rows = [(outcome, 2.0 / UNIVERSE_SIZE) for outcome in OUTCOMES]
        with self.assertRaisesRegex(ValueError, "does_not_sum_to_one"):
            validate_exact5_pmf_structure(rows)

    def test_overflowing_probability_is_rejected(self):
        rows = uniform_entries()
        rows[0] = (rows[0][0], 10 ** 10000)
        with self.assertRaisesRegex(ValueError, "finite"):
            validate_exact5_pmf_structure(rows)

    def test_boolean_probability_is_rejected(self):
        rows = uniform_entries()
        rows[0] = (rows[0][0], True)
        with self.assertRaisesRegex(ValueError, "real_number"):
            validate_exact5_pmf_structure(rows)

    def test_unsorted_and_duplicate_numbers_are_rejected(self):
        rows = uniform_entries()
        rows[0] = ((2, 1, 3, 4, 5), rows[0][1])
        with self.assertRaisesRegex(ValueError, "sorted"):
            validate_exact5_pmf_structure(rows)
        rows = uniform_entries()
        rows[0] = ((1, 1, 3, 4, 5), rows[0][1])
        with self.assertRaisesRegex(ValueError, "distinct"):
            validate_exact5_pmf_structure(rows)

    def test_out_of_range_number_is_rejected(self):
        rows = uniform_entries()
        rows[0] = ((0, 2, 3, 4, 5), rows[0][1])
        with self.assertRaisesRegex(ValueError, "out_of_range"):
            validate_exact5_pmf_structure(rows)

    def test_int_subclass_with_custom_format_is_rejected(self):
        rows = uniform_entries()
        outcome = list(rows[0][0])
        outcome[0] = FormatChangingInt(outcome[0])
        rows[0] = (tuple(outcome), rows[0][1])
        with self.assertRaisesRegex(ValueError, "plain_integers"):
            validate_exact5_pmf_structure(rows)

    def test_boolean_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "mass_tolerance"):
            validate_exact5_pmf_structure(uniform_entries(), mass_tolerance=True)

    def test_excessively_permissive_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "mass_tolerance"):
            validate_exact5_pmf_structure(uniform_entries(), mass_tolerance=0.01)

    def test_positive_probability_that_underflows_binary64_is_rejected(self):
        rows = uniform_entries()
        rows[0] = (rows[0][0], Fraction(1, 10 ** 500))
        with self.assertRaisesRegex(ValueError, "underflow"):
            validate_exact5_pmf_structure(rows)

    def test_overflowing_total_probability_mass_is_rejected(self):
        rows = [(outcome, 1e308) for outcome in OUTCOMES]
        with self.assertRaisesRegex(ValueError, "mass_overflow|does_not_sum_to_one"):
            validate_exact5_pmf_structure(rows)


class TestExact5PMFBinding(unittest.TestCase):
    def report(self):
        return {
            "verification_scope": "STRUCTURAL_ONLY_UNAUTHENTICATED",
            "outcome_count": UNIVERSE_SIZE,
            "canonical_sha256": "a" * 64,
        }

    def bind(self, **overrides):
        values = {
            "structural_report": self.report(),
            "target_id": "CHISPAZO-CLASICO-12345",
            "protocol_sha256": "b" * 64,
            "model_sha256": "c" * 64,
        }
        values.update(overrides)
        return bind_exact5_pmf_to_target(**values)

    def test_binding_is_canonical_and_explicitly_unauthenticated(self):
        result = self.bind()
        self.assertEqual(result["binding"]["outcome_count"], 98280)
        self.assertEqual(result["binding"]["target_id"], "CHISPAZO-CLASICO-12345")
        self.assertEqual(len(result["binding_sha256"]), 64)
        self.assertEqual(result["binding_scope"], "CONTENT_BINDING_ONLY_UNAUTHENTICATED")
        self.assertFalse(result["producer_authenticated"])
        self.assertFalse(result["trusted_timestamp_verified"])
        self.assertFalse(result["custody_verified"])
        self.assertFalse(result["target_close_order_verified"])
        self.assertFalse(result["edge_certified"])
        self.assertFalse(result["promotion_authorized"])

    def test_binding_digest_changes_when_target_changes(self):
        first = self.bind()
        second = self.bind(target_id="CHISPAZO-CLASICO-12346")
        self.assertNotEqual(first["binding_sha256"], second["binding_sha256"])

    def test_binding_digest_changes_when_protocol_changes(self):
        first = self.bind()
        second = self.bind(protocol_sha256="d" * 64)
        self.assertNotEqual(first["binding_sha256"], second["binding_sha256"])

    def test_binding_digest_changes_when_model_changes(self):
        first = self.bind()
        second = self.bind(model_sha256="e" * 64)
        self.assertNotEqual(first["binding_sha256"], second["binding_sha256"])

    def test_incomplete_structural_report_is_rejected(self):
        report = self.report()
        report["outcome_count"] -= 1
        with self.assertRaisesRegex(ValueError, "complete_universe"):
            self.bind(structural_report=report)

    def test_untrusted_or_wrong_scope_report_is_rejected(self):
        report = self.report()
        report["verification_scope"] = "VERIFIED"
        with self.assertRaisesRegex(ValueError, "structural_validation_required"):
            self.bind(structural_report=report)

    def test_malformed_digest_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "lowercase_sha256"):
            self.bind(model_sha256="G" * 64)

    def test_blank_or_noncanonical_target_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "target_id"):
            self.bind(target_id=" ")


    def test_binding_verifier_recomputes_canonical_digest(self):
        binding = self.bind()
        result = verify_exact5_pmf_binding(
            binding,
            expected_target_id="CHISPAZO-CLASICO-12345",
            expected_protocol_sha256="b" * 64,
            expected_model_sha256="c" * 64,
            expected_pmf_sha256="a" * 64,
        )
        self.assertTrue(result["binding_content_verified"])
        self.assertFalse(result["producer_authenticated"])
        self.assertFalse(result["custody_verified"])
        self.assertFalse(result["edge_certified"])
        self.assertFalse(result["promotion_authorized"])

    def test_binding_verifier_rejects_target_substitution(self):
        binding = self.bind()
        with self.assertRaisesRegex(ValueError, "binding_mismatch:target_id"):
            verify_exact5_pmf_binding(
                binding,
                expected_target_id="CHISPAZO-CLASICO-99999",
                expected_protocol_sha256="b" * 64,
                expected_model_sha256="c" * 64,
                expected_pmf_sha256="a" * 64,
            )

    def test_binding_verifier_rejects_mutated_envelope_and_digest(self):
        binding = self.bind()
        binding["binding"]["model_sha256"] = "d" * 64
        with self.assertRaisesRegex(ValueError, "binding_mismatch:model_sha256"):
            verify_exact5_pmf_binding(
                binding,
                expected_target_id="CHISPAZO-CLASICO-12345",
                expected_protocol_sha256="b" * 64,
                expected_model_sha256="c" * 64,
                expected_pmf_sha256="a" * 64,
            )

    def test_binding_verifier_rejects_digest_tampering(self):
        binding = self.bind()
        binding["binding_sha256"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "binding_digest_mismatch"):
            verify_exact5_pmf_binding(
                binding,
                expected_target_id="CHISPAZO-CLASICO-12345",
                expected_protocol_sha256="b" * 64,
                expected_model_sha256="c" * 64,
                expected_pmf_sha256="a" * 64,
            )


if __name__ == "__main__":
    unittest.main()
