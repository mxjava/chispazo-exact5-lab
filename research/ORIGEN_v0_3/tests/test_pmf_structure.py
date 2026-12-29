import math
import unittest
from itertools import combinations

from origen.pmf import UNIVERSE_SIZE, validate_exact5_pmf_structure

OUTCOMES = list(combinations(range(1, 29), 5))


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

    def test_boolean_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "mass_tolerance"):
            validate_exact5_pmf_structure(uniform_entries(), mass_tolerance=True)


if __name__ == "__main__":
    unittest.main()
