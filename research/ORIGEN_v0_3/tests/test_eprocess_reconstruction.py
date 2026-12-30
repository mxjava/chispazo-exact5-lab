import math
import unittest
from itertools import combinations

from origen.eprocess import (
    PROCESS_SCOPE,
    UNIFORM_NULL_PROBABILITY,
    reconstruct_exact5_e_process,
)
from origen.pmf import (
    UNIVERSE_SIZE,
    bind_exact5_pmf_to_target,
    validate_exact5_pmf_structure,
)

OUTCOMES = list(combinations(range(1, 29), 5))
PROTOCOL = "b" * 64
MODEL = "c" * 64

class FormatChangingInt(int):
    """Adversarial int subtype with caller-controlled formatting."""

    def __format__(self, format_spec):
        return "99"


class StatefulFloat(float):
    """Adversarial Real whose value changes after repeated float conversion."""

    def __new__(cls, value, replacement):
        instance = super().__new__(cls, value)
        instance.calls = 0
        instance.replacement = replacement
        return instance

    def __float__(self):
        self.calls += 1
        if self.calls >= 3:
            return self.replacement
        return float.__float__(self)


class StatefulOutcome(list):
    """Adversarial list whose yielded outcome changes on a later traversal."""

    def __init__(self, initial, replacement):
        super().__init__(initial)
        self.iterations = 0
        self.replacement = replacement

    def __iter__(self):
        self.iterations += 1
        if self.iterations >= 3:
            return iter(self.replacement)
        return list.__iter__(self)



def make_entries(observed_probability=None, donor_probability=None):
    base = UNIFORM_NULL_PROBABILITY
    rows = [(outcome, base) for outcome in OUTCOMES]
    if observed_probability is not None:
        if observed_probability == 1.0:
            rows = [(outcome, 0.0) for outcome in OUTCOMES]
            rows[0] = (OUTCOMES[0], 1.0)
        else:
            if donor_probability is None:
                donor_probability = 0.0
            remainder = 1.0 - observed_probability - donor_probability
            if remainder < 0.0:
                raise ValueError("test_fixture_probability_mass_exceeds_one")
            tail_probability = remainder / (len(OUTCOMES) - 2)
            rows[0] = (OUTCOMES[0], observed_probability)
            rows[1] = (OUTCOMES[1], donor_probability)
            rows[2:] = [
                (outcome, tail_probability) for outcome in OUTCOMES[2:]
            ]
    return rows


def make_record(target_id, sequence_index, entries, observed=OUTCOMES[0]):
    report = validate_exact5_pmf_structure(entries)
    binding = bind_exact5_pmf_to_target(
        report,
        target_id=target_id,
        protocol_sha256=PROTOCOL,
        model_sha256=MODEL,
    )
    return {
        "target_id": target_id,
        "sequence_index": sequence_index,
        "observed_outcome": observed,
        "pmf_entries": entries,
        "binding_report": binding,
    }


class TestExact5EProcess(unittest.TestCase):
    def test_reconstructs_full_path_and_stays_unauthenticated(self):
        first = make_entries(2 * UNIFORM_NULL_PROBABILITY, 0.0)
        second = make_entries()
        result = reconstruct_exact5_e_process(
            [
                make_record("draw-1", 1, first),
                make_record("draw-2", 2, second),
            ],
            expected_target_ids=["draw-1", "draw-2"],
            protocol_sha256=PROTOCOL,
            model_sha256=MODEL,
        )
        self.assertEqual(result["status"], PROCESS_SCOPE)
        self.assertEqual(result["target_count"], 2)
        self.assertAlmostEqual(result["path"][0]["likelihood_ratio_increment"], 2.0)
        self.assertAlmostEqual(result["final_log_e_value"], math.log(2.0))
        self.assertAlmostEqual(result["maximum_log_e_value"], math.log(2.0))
        self.assertEqual(result["maximum_at"]["target_id"], "draw-1")
        self.assertIsNone(result["first_crossing"])
        self.assertFalse(result["statistical_inputs_authenticated"])
        self.assertFalse(result["chronology_verified"])
        self.assertFalse(result["edge_certified"])
        self.assertFalse(result["promotion_authorized"])

    def test_reconstructs_first_crossing_from_path(self):
        all_mass_on_observed = make_entries(1.0, 0.0)
        result = reconstruct_exact5_e_process(
            [make_record("draw-1", 1, all_mass_on_observed)],
            expected_target_ids=["draw-1"],
            protocol_sha256=PROTOCOL,
            model_sha256=MODEL,
            alpha=0.05,
        )
        self.assertEqual(result["first_crossing"]["sequence_index"], 1)
        self.assertGreaterEqual(result["final_log_e_value"], math.log(20.0))
        self.assertGreaterEqual(result["maximum_log_e_value"], math.log(20.0))

    def test_maximum_and_first_crossing_survive_later_wealth_drawdown(self):
        # First target produces LR=30 and crosses 1/alpha=20.
        # Second target produces LR=1e-6, so final wealth falls below 20.
        first_probability = 30 * UNIFORM_NULL_PROBABILITY
        second_probability = 1e-6 * UNIFORM_NULL_PROBABILITY
        first = make_entries(first_probability, 1.0 - first_probability)
        second = make_entries(second_probability, 1.0 - second_probability)
        result = reconstruct_exact5_e_process(
            [
                make_record("draw-1", 1, first),
                make_record("draw-2", 2, second),
            ],
            expected_target_ids=["draw-1", "draw-2"],
            protocol_sha256=PROTOCOL,
            model_sha256=MODEL,
            alpha=0.05,
        )
        self.assertEqual(result["first_crossing"]["sequence_index"], 1)
        self.assertAlmostEqual(result["maximum_log_e_value"], math.log(30.0))
        self.assertEqual(result["maximum_at"]["target_id"], "draw-1")
        self.assertLess(result["final_log_e_value"], math.log(20.0))
        self.assertAlmostEqual(
            result["final_log_e_value"],
            math.log(30.0) + math.log(1e-6),
        )

    def test_pmf_mutation_after_binding_is_rejected(self):
        entries = make_entries()
        record = make_record("draw-1", 1, entries)
        # Mutate a probability after the binding was computed.
        record["pmf_entries"][0] = (OUTCOMES[0], 2 * UNIFORM_NULL_PROBABILITY)
        record["pmf_entries"][1] = (OUTCOMES[1], 0.0)
        with self.assertRaisesRegex(ValueError, "binding_mismatch"):
            reconstruct_exact5_e_process(
                [record],
                expected_target_ids=["draw-1"],
                protocol_sha256=PROTOCOL,
                model_sha256=MODEL,
            )

    def test_zero_probability_is_absorbing_and_not_clipped(self):
        zero_on_observed = make_entries(0.0, 2 * UNIFORM_NULL_PROBABILITY)
        result = reconstruct_exact5_e_process(
            [make_record("draw-1", 1, zero_on_observed)],
            expected_target_ids=["draw-1"],
            protocol_sha256=PROTOCOL,
            model_sha256=MODEL,
        )
        self.assertEqual(result["path"][0]["forecast_probability"], 0.0)
        self.assertEqual(result["path"][0]["log_e_increment"], float("-inf"))
        self.assertEqual(result["final_log_e_value"], float("-inf"))
        self.assertIsNone(result["first_crossing"])

    def test_observed_outcome_int_subclass_is_rejected(self):
        record = make_record("draw-1", 1, make_entries())
        record["observed_outcome"] = (FormatChangingInt(1), 2, 3, 4, 5)
        with self.assertRaisesRegex(ValueError, "plain_integers"):
            reconstruct_exact5_e_process(
                [record],
                expected_target_ids=["draw-1"],
                protocol_sha256=PROTOCOL,
                model_sha256=MODEL,
            )

    def test_missing_target_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "cardinality_mismatch"):
            reconstruct_exact5_e_process(
                [],
                expected_target_ids=["draw-1"],
                protocol_sha256=PROTOCOL,
                model_sha256=MODEL,
            )

    def test_reordered_target_is_rejected(self):
        entries = make_entries()
        rows = [
            make_record("draw-2", 1, entries),
            make_record("draw-1", 2, entries),
        ]
        with self.assertRaisesRegex(ValueError, "target_order_or_identity"):
            reconstruct_exact5_e_process(
                rows,
                expected_target_ids=["draw-1", "draw-2"],
                protocol_sha256=PROTOCOL,
                model_sha256=MODEL,
            )

    def test_duplicate_expected_targets_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "must_be_unique"):
            reconstruct_exact5_e_process(
                [],
                expected_target_ids=["draw-1", "draw-1"],
                protocol_sha256=PROTOCOL,
                model_sha256=MODEL,
            )

    def test_boolean_sequence_index_is_rejected(self):
        record = make_record("draw-1", True, make_entries())
        with self.assertRaisesRegex(ValueError, "sequence_index_mismatch"):
            reconstruct_exact5_e_process(
                [record],
                expected_target_ids=["draw-1"],
                protocol_sha256=PROTOCOL,
                model_sha256=MODEL,
            )

    def test_tampered_pmf_binding_is_rejected(self):
        record = make_record("draw-1", 1, make_entries())
        record["binding_report"]["binding"]["target_id"] = "other-draw"
        with self.assertRaisesRegex(ValueError, "binding_mismatch:target_id"):
            reconstruct_exact5_e_process(
                [record],
                expected_target_ids=["draw-1"],
                protocol_sha256=PROTOCOL,
                model_sha256=MODEL,
            )


    def test_noncanonical_protocol_hash_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "protocol_sha256_must_be_lowercase_sha256"):
            reconstruct_exact5_e_process(
                [],
                expected_target_ids=["draw-1"],
                protocol_sha256="G" * 64,
                model_sha256=MODEL,
            )

    def test_string_is_not_accepted_as_target_ledger(self):
        with self.assertRaisesRegex(ValueError, "iterable_of_ids"):
            reconstruct_exact5_e_process(
                [],
                expected_target_ids="draw-1",
                protocol_sha256=PROTOCOL,
                model_sha256=MODEL,
            )

    def test_noncanonical_target_id_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "canonical_strings"):
            reconstruct_exact5_e_process(
                [],
                expected_target_ids=[" draw-1 "],
                protocol_sha256=PROTOCOL,
                model_sha256=MODEL,
            )

    def test_extra_record_field_is_rejected(self):
        record = make_record("draw-1", 1, make_entries())
        record["producer_supplied_log_e_value"] = 999999
        with self.assertRaisesRegex(ValueError, "record_schema_mismatch"):
            reconstruct_exact5_e_process(
                [record],
                expected_target_ids=["draw-1"],
                protocol_sha256=PROTOCOL,
                model_sha256=MODEL,
            )

    def test_observed_outcome_mutation_changes_recomputed_increment(self):
        entries = make_entries(2 * UNIFORM_NULL_PROBABILITY, 0.0)
        record = make_record("draw-1", 1, entries, observed=OUTCOMES[1])
        result = reconstruct_exact5_e_process(
            [record],
            expected_target_ids=["draw-1"],
            protocol_sha256=PROTOCOL,
            model_sha256=MODEL,
        )
        self.assertEqual(result["path"][0]["forecast_probability"], 0.0)
        self.assertEqual(result["final_log_e_value"], float("-inf"))


    def test_stateful_probability_is_not_reconverted_after_binding(self):
        entries = make_entries()
        stateful_probability = StatefulFloat(
            UNIFORM_NULL_PROBABILITY, 1.0
        )
        entries[0] = (OUTCOMES[0], stateful_probability)
        record = make_record("draw-1", 1, entries)

        result = reconstruct_exact5_e_process(
            [record],
            expected_target_ids=["draw-1"],
            protocol_sha256=PROTOCOL,
            model_sha256=MODEL,
        )

        self.assertEqual(stateful_probability.calls, 2)
        self.assertAlmostEqual(
            result["path"][0]["forecast_probability"],
            UNIFORM_NULL_PROBABILITY,
        )
        self.assertAlmostEqual(
            result["path"][0]["likelihood_ratio_increment"], 1.0
        )
        self.assertFalse(result["promotion_authorized"])

    def test_stateful_outcome_is_not_reiterated_after_binding(self):
        entries = make_entries(0.0, 1.0)
        observed = OUTCOMES[0]
        second_original = OUTCOMES[2]
        second_replacement = OUTCOMES[0]
        first_mutating_outcome = StatefulOutcome(observed, OUTCOMES[1])
        second_mutating_outcome = StatefulOutcome(
            second_original, second_replacement
        )
        entries[0] = (first_mutating_outcome, 0.0)
        entries[1] = (second_mutating_outcome, 1.0)
        entries[2] = (OUTCOMES[1], 0.0)
        record = make_record("draw-1", 1, entries, observed=observed)

        result = reconstruct_exact5_e_process(
            [record],
            expected_target_ids=["draw-1"],
            protocol_sha256=PROTOCOL,
            model_sha256=MODEL,
        )

        self.assertEqual(first_mutating_outcome.iterations, 2)
        self.assertEqual(second_mutating_outcome.iterations, 2)
        self.assertEqual(result["path"][0]["forecast_probability"], 0.0)
        self.assertEqual(result["final_log_e_value"], float("-inf"))
        self.assertFalse(result["promotion_authorized"])

    def test_invalid_alpha_is_rejected(self):
        for alpha in (True, 0.0, 1.0, float("nan"), float("inf")):
            with self.subTest(alpha=alpha):
                with self.assertRaisesRegex(ValueError, "alpha_must_be"):
                    reconstruct_exact5_e_process(
                        [],
                        expected_target_ids=["draw-1"],
                        protocol_sha256=PROTOCOL,
                        model_sha256=MODEL,
                        alpha=alpha,
                    )


if __name__ == "__main__":
    unittest.main()
