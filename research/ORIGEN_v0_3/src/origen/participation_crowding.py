"""Non-predictive Chispazo participation-crowding diagnostics.

These functions estimate how many other simple lines may share a prize
conditional on a future result. They do not change or estimate the draw
probability. Inputs must be historical, modality-matched, pre-target data.
Cancelled/void entries must be removed before calling the estimator.
"""
from __future__ import annotations

import heapq
from collections import defaultdict
from itertools import combinations
from math import fsum, isfinite
from numbers import Real
from typing import Iterable, Mapping, Sequence

UNIVERSE_SIZE = 98_280
NUMBER_MIN = 1
NUMBER_MAX = 28
DRAW_SIZE = 5
EXACT4_OUTCOMES_PER_LINE = 115


def _canonical_selection(numbers: Sequence[int]) -> tuple[int, ...]:
    if isinstance(numbers, (str, bytes)):
        raise ValueError("selection_must_be_a_sequence_of_numbers")
    try:
        values = tuple(numbers)
    except TypeError as exc:
        raise ValueError("selection_must_be_a_sequence_of_numbers") from exc
    if len(values) not in (5, 6, 7):
        raise ValueError("participation_must_select_5_6_or_7_numbers")
    if any(
        isinstance(value, bool)
        or not isinstance(value, int)
        or not NUMBER_MIN <= value <= NUMBER_MAX
        for value in values
    ):
        raise ValueError("selection_numbers_must_be_integers_between_1_and_28")
    if len(set(values)) != len(values):
        raise ValueError("selection_numbers_must_be_distinct")
    return tuple(sorted(values))


def expand_participation(numbers: Sequence[int]) -> tuple[tuple[int, ...], ...]:
    """Expand 5/6/7 selected numbers into 1/6/21 simple five-number lines."""
    selection = _canonical_selection(numbers)
    return tuple(combinations(selection, DRAW_SIZE))


def estimate_mean_line_frequencies(
    draws: Iterable[Iterable[Sequence[int]]],
) -> tuple[dict[tuple[int, ...], float], int]:
    """Estimate mean simple-line counts per draw from prior comparable draws.

    Each item in draws is one historical draw. Each inner item is one active
    participation (5, 6 or 7 selected numbers). Callers must first resolve
    cancellations, refunds, duplicate/void records and modality. Multiple
    plays are expanded to 6 or 21 simple lines as specified by Chispazo rules.
    """
    totals: dict[tuple[int, ...], int] = defaultdict(int)
    draw_count = 0
    for draw in draws:
        draw_count += 1
        for participation in draw:
            for line in expand_participation(participation):
                totals[line] += 1
    if draw_count == 0:
        raise ValueError("at_least_one_historical_draw_is_required")
    return (
        {line: count / draw_count for line, count in totals.items()},
        draw_count,
    )


def _normalize_line_frequencies(
    line_frequencies: Mapping[Sequence[int], Real],
) -> dict[tuple[int, ...], float]:
    if not isinstance(line_frequencies, Mapping):
        raise ValueError("line_frequencies_must_be_a_mapping")
    normalized: dict[tuple[int, ...], float] = {}
    for raw_line, raw_count in line_frequencies.items():
        line = _canonical_selection(raw_line)
        if len(line) != DRAW_SIZE:
            raise ValueError("line_frequency_key_must_contain_exactly_5_numbers")
        if isinstance(raw_count, bool) or not isinstance(raw_count, Real):
            raise ValueError("line_frequency_must_be_a_finite_nonnegative_number")
        try:
            count = float(raw_count)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("line_frequency_must_be_a_finite_nonnegative_number") from exc
        if not isfinite(count) or count < 0:
            raise ValueError("line_frequency_must_be_a_finite_nonnegative_number")
        if line in normalized:
            raise ValueError("duplicate_canonical_line_frequency_key")
        normalized[line] = count
    return normalized


def build_exact4_draw_crowding(
    line_frequencies: Mapping[Sequence[int], Real],
) -> dict[tuple[int, ...], float]:
    """Build expected counts of other 4/5 winning lines for every possible draw.

    For a hypothetical five-number result D, let Q(S) be the total expected
    frequency of all five-number lines containing a given four-number subset S.
    Then the expected number of other lines matching exactly four numbers is
    sum(Q(S) for the five 4-subsets S of D) - 5 * frequency(D).

    This identity avoids a 98,280 x 115 nested enumeration. Values are
    expected counts per target draw, not observed target-draw information.
    """
    frequencies = _normalize_line_frequencies(line_frequencies)
    four_subset_totals: dict[tuple[int, ...], float] = defaultdict(float)
    for line, frequency in frequencies.items():
        for subset in combinations(line, 4):
            four_subset_totals[subset] += frequency

    result: dict[tuple[int, ...], float] = {}
    for draw in combinations(range(NUMBER_MIN, NUMBER_MAX + 1), DRAW_SIZE):
        subtotal = fsum(
            four_subset_totals.get(subset, 0.0)
            for subset in combinations(draw, 4)
        )
        crowding = subtotal - DRAW_SIZE * frequencies.get(draw, 0.0)
        if crowding < 0.0:
            if abs(crowding) <= 1e-12 * max(1.0, abs(subtotal)):
                crowding = 0.0
            else:
                raise ArithmeticError("negative_exact4_crowding_from_invalid_input")
        result[draw] = crowding
    return result


def _score_candidate_normalized(
    line: tuple[int, ...],
    frequencies: Mapping[tuple[int, ...], float],
    exact4_draw_crowding: Mapping[tuple[int, ...], float],
) -> dict:
    exact4_shares = []
    exact4_counts = []
    for four in combinations(line, 4):
        for outside in range(NUMBER_MIN, NUMBER_MAX + 1):
            if outside in line:
                continue
            draw = tuple(sorted((*four, outside)))
            if draw not in exact4_draw_crowding:
                raise ValueError("exact4_draw_crowding_table_is_incomplete")
            count = exact4_draw_crowding[draw]
            if (
                isinstance(count, bool)
                or not isinstance(count, Real)
                or not isfinite(float(count))
                or float(count) < 0
            ):
                raise ValueError("exact4_draw_crowding_contains_invalid_count")
            count = float(count)
            exact4_counts.append(count)
            exact4_shares.append(1.0 / (1.0 + count))

    if len(exact4_shares) != EXACT4_OUTCOMES_PER_LINE:
        raise ArithmeticError("exact4_outcome_enumeration_mismatch")

    exact5_count = frequencies.get(line, 0.0)
    return {
        "candidate": line,
        "estimated_other_exact5_lines_per_draw": exact5_count,
        "exact5_prize_share_proxy": 1.0 / (1.0 + exact5_count),
        "mean_estimated_other_exact4_lines": fsum(exact4_counts) / EXACT4_OUTCOMES_PER_LINE,
        "mean_exact4_prize_share_proxy": fsum(exact4_shares) / EXACT4_OUTCOMES_PER_LINE,
        "worst_exact4_prize_share_proxy": min(exact4_shares),
        "exact5_draw_probability_unchanged": 1.0 / UNIVERSE_SIZE,
        "exact4_draw_probability_unchanged": EXACT4_OUTCOMES_PER_LINE / UNIVERSE_SIZE,
        "interpretation": "PRIZE_SHARING_DIAGNOSTIC_NOT_DRAW_PREDICTION",
    }


def score_candidate_line(
    candidate: Sequence[int],
    line_frequencies: Mapping[Sequence[int], Real],
    exact4_draw_crowding: Mapping[tuple[int, ...], float],
) -> dict:
    """Score conditional prize-sharing proxies for one future simple line.

    The 5/5 proxy is 1/(1 + estimated other identical lines per draw).
    The 4/5 proxy averages 1/(1 + estimated other exact-4 winning lines)
    over the 115 equally likely results that give this candidate exactly 4 hits.

    These are plug-in sharing proxies, not exact expected payouts: the
    variance of future participation counts and draw-specific prize-pool
    transfers are not modelled. Draw probabilities remain exactly 1/98,280
    for 5/5 and 115/98,280 for exactly 4/5 under a uniform 5-of-28 draw.
    """
    line = _canonical_selection(candidate)
    if len(line) != DRAW_SIZE:
        raise ValueError("candidate_must_contain_exactly_5_numbers")
    frequencies = _normalize_line_frequencies(line_frequencies)
    if not isinstance(exact4_draw_crowding, Mapping):
        raise ValueError("exact4_draw_crowding_must_be_a_mapping")
    return _score_candidate_normalized(line, frequencies, exact4_draw_crowding)

def rank_candidate_lines(
    line_frequencies: Mapping[Sequence[int], Real],
    *,
    top_k: int = 25,
) -> dict:
    """Return separate top lists for 5/5 and 4/5 sharing proxies.

    No arbitrary weighted objective combines the two prize tiers. Ties prefer
    lexicographically smaller lines only for deterministic output.
    """
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k_must_be_a_positive_integer")
    frequencies = _normalize_line_frequencies(line_frequencies)
    crowding = build_exact4_draw_crowding(frequencies)
    top5: list[tuple[tuple, int, dict]] = []
    top4: list[tuple[tuple, int, dict]] = []

    for index, candidate in enumerate(
        combinations(range(NUMBER_MIN, NUMBER_MAX + 1), DRAW_SIZE)
    ):
        score = _score_candidate_normalized(candidate, frequencies, crowding)
        tie_break = tuple(-number for number in candidate)
        key5 = (
            score["exact5_prize_share_proxy"],
            score["mean_exact4_prize_share_proxy"],
            tie_break,
        )
        key4 = (
            score["mean_exact4_prize_share_proxy"],
            score["exact5_prize_share_proxy"],
            tie_break,
        )
        item5 = (key5, index, score)
        item4 = (key4, index, score)
        if len(top5) < top_k:
            heapq.heappush(top5, item5)
        elif key5 > top5[0][0]:
            heapq.heapreplace(top5, item5)
        if len(top4) < top_k:
            heapq.heappush(top4, item4)
        elif key4 > top4[0][0]:
            heapq.heapreplace(top4, item4)

    return {
        "ranking_scope": "PRIZE_SHARING_DIAGNOSTIC_ONLY",
        "probability_of_5_hits_per_simple_line": 1.0 / UNIVERSE_SIZE,
        "probability_of_exactly_4_hits_per_simple_line": EXACT4_OUTCOMES_PER_LINE / UNIVERSE_SIZE,
        "draw_probabilities_change": False,
        "top_5_5_share_proxy": [
            item[2] for item in sorted(top5, key=lambda item: item[0], reverse=True)
        ],
        "top_4_5_share_proxy": [
            item[2] for item in sorted(top4, key=lambda item: item[0], reverse=True)
        ],
        "limitations": [
            "requires authenticated complete participation files or validated aggregate counts",
            "uses only prior modality-matched draws and cannot use target or future participations",
            "historical mean frequencies may not predict future participation behaviour",
            "share proxies do not model future count variance or prize-pool transfers",
            "does not increase the probability of drawing any selected line",
        ],
    }
