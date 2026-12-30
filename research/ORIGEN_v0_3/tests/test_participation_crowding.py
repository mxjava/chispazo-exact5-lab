import math
import unittest
from itertools import combinations

from origen.participation_crowding import (
    build_exact4_draw_crowding,
    estimate_mean_line_frequencies,
    expand_participation,
    score_candidate_line,
    rank_candidate_lines,
)

class FormatChangingInt(int):
    """Adversarial integer subclass with custom formatting behaviour."""

    def __format__(self, format_spec):
        return "99"



class TestParticipationCrowding(unittest.TestCase):
    def test_simple_and_multiple_participations_expand_by_rule(self):
        self.assertEqual(len(expand_participation([1, 2, 3, 4, 5])), 1)
        self.assertEqual(len(expand_participation([1, 2, 3, 4, 5, 6])), 6)
        seven = expand_participation([1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(len(seven), 21)
        self.assertEqual(len(set(seven)), 21)
        self.assertTrue(all(len(line) == 5 for line in seven))

    def test_invalid_participations_fail_closed(self):
        invalid = (
            [1, 2, 3, 4],
            [1, 2, 3, 4, 29],
            [1, 2, 3, 4, True],
            [1, 2, 3, 4, 5, 5],
            [1, 2, 3, 4, 5, 6, 7, 8],
            "1,2,3,4,5",
        )
        for value in invalid:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    expand_participation(value)

    def test_integer_subclasses_are_rejected_from_participations_and_candidates(self):
        with self.assertRaisesRegex(ValueError, "selection_numbers_must_be_integers"):
            expand_participation([FormatChangingInt(1), 2, 3, 4, 5])

        with self.assertRaisesRegex(ValueError, "selection_numbers_must_be_integers"):
            score_candidate_line(
                (FormatChangingInt(1), 2, 3, 4, 5),
                {},
                {},
            )

    def test_integer_subclass_is_rejected_for_top_k(self):
        with self.assertRaisesRegex(ValueError, "top_k_must_be_a_positive_integer"):
            rank_candidate_lines({}, top_k=FormatChangingInt(1))

    def test_mean_line_frequencies_normalize_by_draw_not_by_ticket(self):
        draws = [
            [[1, 2, 3, 4, 5, 6]],
            [[1, 2, 3, 4, 5]],
        ]
        frequencies, draw_count = estimate_mean_line_frequencies(draws)
        self.assertEqual(draw_count, 2)
        self.assertEqual(len(frequencies), 6)
        self.assertAlmostEqual(frequencies[(1, 2, 3, 4, 5)], 1.0)
        self.assertAlmostEqual(frequencies[(1, 2, 3, 4, 6)], 0.5)

    def test_exact4_crowding_identity_and_popularity_effect(self):
        popular = (1, 2, 3, 4, 5)
        disjoint = (24, 25, 26, 27, 28)
        frequencies = {popular: 10.0}
        crowding = build_exact4_draw_crowding(frequencies)

        self.assertEqual(len(crowding), math.comb(28, 5))
        self.assertAlmostEqual(crowding[popular], 0.0)
        self.assertAlmostEqual(crowding[(1, 2, 3, 4, 6)], 10.0)

        popular_score = score_candidate_line(popular, frequencies, crowding)
        disjoint_score = score_candidate_line(disjoint, frequencies, crowding)

        self.assertAlmostEqual(popular_score["exact5_prize_share_proxy"], 1.0 / 11.0)
        self.assertAlmostEqual(popular_score["mean_exact4_prize_share_proxy"], 1.0 / 11.0)
        self.assertAlmostEqual(disjoint_score["exact5_prize_share_proxy"], 1.0)
        self.assertAlmostEqual(disjoint_score["mean_exact4_prize_share_proxy"], 1.0)
        self.assertEqual(popular_score["exact5_draw_probability_unchanged"], 1.0 / 98280.0)
        self.assertEqual(popular_score["exact4_draw_probability_unchanged"], 115.0 / 98280.0)
        self.assertEqual(popular_score["interpretation"], "PRIZE_SHARING_DIAGNOSTIC_NOT_DRAW_PREDICTION")

    def test_empty_historical_frequencies_give_equal_sharing_proxies(self):
        crowding = build_exact4_draw_crowding({})
        a = score_candidate_line((1, 2, 3, 4, 5), {}, crowding)
        b = score_candidate_line((6, 7, 8, 9, 10), {}, crowding)
        self.assertEqual(a["exact5_prize_share_proxy"], 1.0)
        self.assertEqual(b["exact5_prize_share_proxy"], 1.0)
        self.assertEqual(a["mean_exact4_prize_share_proxy"], 1.0)
        self.assertEqual(b["mean_exact4_prize_share_proxy"], 1.0)

    def test_nonempty_historical_draws_required_for_frequency_estimate(self):
        with self.assertRaisesRegex(ValueError, "at_least_one"):
            estimate_mean_line_frequencies([])

    def test_full_universe_rank_keeps_4_5_and_5_5_objectives_separate(self):
        popular = (1, 2, 3, 4, 5)
        result = rank_candidate_lines({popular: 10.0}, top_k=1)
        self.assertEqual(result["ranking_scope"], "PRIZE_SHARING_DIAGNOSTIC_ONLY")
        self.assertFalse(result["draw_probabilities_change"])
        best5 = result["top_5_5_share_proxy"][0]
        best4 = result["top_4_5_share_proxy"][0]
        self.assertLessEqual(len(set(best5["candidate"]) & set(popular)), 2)
        self.assertLessEqual(len(set(best4["candidate"]) & set(popular)), 2)
        self.assertEqual(best5["exact5_prize_share_proxy"], 1.0)
        self.assertEqual(best4["mean_exact4_prize_share_proxy"], 1.0)
        self.assertEqual(len(result["top_5_5_share_proxy"]), 1)
        self.assertEqual(len(result["top_4_5_share_proxy"]), 1)

if __name__ == "__main__":
    unittest.main()
