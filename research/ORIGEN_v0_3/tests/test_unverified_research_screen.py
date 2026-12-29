import math
import unittest

from origen.evaluation import evaluate_log_scores
from origen.multiplicity import holm_bonferroni

P0 = 1.0 / 98280.0
GATES = {
    "preregistered": True,
    "untouched_prospective": True,
    "independent_custody": True,
    "data_integrity_pass": True,
    "two_prospective_outputs": True,
    "pmf_custody_verified": True,
    "complete_target_ledger": True,
    "official_modality_verified": True,
    "preclose_snapshot_verified": True,
}

class TestUnverifiedResearchScreen(unittest.TestCase):
    def payload(self):
        return dict(
            observations=[{"p_alt": 2 * P0, "p_null": P0} for _ in range(120)],
            protocol_status="PREREGISTERED",
            family_p_values={"primary": 0.001},
            primary_test_id="primary",
            gates=dict(GATES),
            exact5_max_log_e_value=math.log(20),
        )

    def test_all_caller_assertions_passing_never_creates_signal_state(self):
        result = evaluate_log_scores(**self.payload())
        self.assertEqual(result["state"], "RESEARCH_ONLY_UNVERIFIED_INPUTS")
        self.assertEqual(result["research_screen_status"], "CALLER_ASSERTIONS_PASS_REQUIRES_EXTERNAL_AUDIT")
        self.assertFalse(result["statistical_inputs_authenticated"])
        self.assertFalse(result["evidence_gates_authenticated"])
        self.assertFalse(result["edge_certified"])
        self.assertFalse(result["promotion_authorized"])
        self.assertIn("caller_supplied_primary_holm", result)
        self.assertIn("caller_supplied_p_value_multiplicity", result)
        self.assertNotIn("primary_holm", result)
        self.assertNotIn("multiplicity", result)

    def test_boolean_e_value_does_not_pass_caller_screen(self):
        data = self.payload()
        data["exact5_max_log_e_value"] = True
        result = evaluate_log_scores(**data)
        self.assertEqual(result["research_screen_status"], "CALLER_ASSERTIONS_DO_NOT_PASS")
        self.assertFalse(result["caller_asserted_exact5_threshold_20_crossed"])

    def test_missing_caller_assertion_stays_research_only(self):
        data = self.payload()
        data["gates"]["independent_custody"] = False
        result = evaluate_log_scores(**data)
        self.assertEqual(result["state"], "RESEARCH_ONLY_UNVERIFIED_INPUTS")
        self.assertEqual(result["research_screen_status"], "CALLER_ASSERTIONS_DO_NOT_PASS")

    def test_boolean_probabilities_are_rejected(self):
        data = self.payload()
        data["observations"][0]["p_alt"] = True
        with self.assertRaisesRegex(ValueError, "invalid_probability_at_row_0"):
            evaluate_log_scores(**data)

    def test_boolean_p_values_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid_p_value"):
            holm_bonferroni({"primary": True})

    def test_boolean_alpha_is_rejected(self):
        data = self.payload()
        data["alpha"] = True
        with self.assertRaisesRegex(ValueError, "alpha_must_be_finite"):
            evaluate_log_scores(**data)

    def test_non_string_hypothesis_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid_p_value"):
            holm_bonferroni({1: 0.01})

    def test_non_mapping_hypothesis_family_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "p_values_must_be_a_nonempty_mapping"):
            holm_bonferroni([0.01, 0.02])

if __name__ == "__main__":
    unittest.main()
