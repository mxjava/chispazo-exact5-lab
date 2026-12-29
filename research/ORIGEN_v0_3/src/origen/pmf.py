"""Structural validation for complete Exact5 probability mass functions.

This module validates shape, normalization and canonical byte identity only.
It does NOT authenticate a producer, prove pre-close custody, verify outcomes,
or certify statistical evidence. Its output is deliberately unauthenticated.
"""
from __future__ import annotations

from hashlib import sha256
from itertools import combinations
from math import fsum, isfinite
from numbers import Real
from typing import Iterable

UNIVERSE_SIZE = 98_280
NUMBER_MIN = 1
NUMBER_MAX = 28
DRAW_SIZE = 5
DEFAULT_MASS_TOLERANCE = 1e-12


def _canonical_outcome(raw: object) -> tuple[int, int, int, int, int]:
    if not isinstance(raw, (tuple, list)) or len(raw) != DRAW_SIZE:
        raise ValueError("outcome_must_contain_exactly_five_numbers")
    values = []
    for value in raw:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("outcome_numbers_must_be_integers")
        if not NUMBER_MIN <= value <= NUMBER_MAX:
            raise ValueError("outcome_number_out_of_range")
        values.append(value)
    if len(set(values)) != DRAW_SIZE:
        raise ValueError("outcome_numbers_must_be_distinct")
    if values != sorted(values):
        raise ValueError("outcome_numbers_must_be_sorted")
    return tuple(values)  # type: ignore[return-value]


def validate_exact5_pmf_structure(
    entries: Iterable[tuple[object, object]],
    *,
    mass_tolerance: float = DEFAULT_MASS_TOLERANCE,
) -> dict:
    """Validate all 98,280 Exact5 outcomes and return a canonical SHA-256.

    Entries yield (five-number outcome, probability) pairs. Probabilities are
    converted to binary64 and encoded using float.hex() in canonical order.
    """
    if isinstance(mass_tolerance, bool) or not isinstance(mass_tolerance, Real):
        raise ValueError("mass_tolerance_must_be_finite_nonnegative_number")
    try:
        tolerance = float(mass_tolerance)
    except (OverflowError, ValueError) as exc:
        raise ValueError("mass_tolerance_must_be_finite_nonnegative_number") from exc
    if not isfinite(tolerance) or tolerance < 0:
        raise ValueError("mass_tolerance_must_be_finite_nonnegative_number")

    probabilities: dict[tuple[int, int, int, int, int], float] = {}
    for index, entry in enumerate(entries):
        if not isinstance(entry, (tuple, list)) or len(entry) != 2:
            raise ValueError(f"entry_must_be_outcome_probability_pair_at_{index}")
        outcome = _canonical_outcome(entry[0])
        if outcome in probabilities:
            raise ValueError(f"duplicate_outcome_at_{index}")
        raw_probability = entry[1]
        if isinstance(raw_probability, bool) or not isinstance(raw_probability, Real):
            raise ValueError(f"probability_must_be_real_number_at_{index}")
        try:
            probability = float(raw_probability)
        except (OverflowError, ValueError) as exc:
            raise ValueError(f"probability_must_be_finite_at_{index}") from exc
        if not isfinite(probability):
            raise ValueError(f"probability_must_be_finite_at_{index}")
        if probability < 0.0:
            raise ValueError(f"probability_must_be_nonnegative_at_{index}")
        probabilities[outcome] = probability

    if len(probabilities) != UNIVERSE_SIZE:
        raise ValueError(f"pmf_must_contain_exactly_{UNIVERSE_SIZE}_unique_outcomes")

    expected = set(combinations(range(NUMBER_MIN, NUMBER_MAX + 1), DRAW_SIZE))
    actual = set(probabilities)
    missing = expected - actual
    extra = actual - expected
    if missing:
        raise ValueError(f"pmf_missing_outcomes:{len(missing)}")
    if extra:
        raise ValueError(f"pmf_contains_outcomes_outside_exact5_universe:{len(extra)}")

    total_mass = fsum(probabilities[outcome] for outcome in sorted(probabilities))
    if abs(total_mass - 1.0) > tolerance:
        raise ValueError("pmf_probability_mass_does_not_sum_to_one")

    digest = sha256()
    for outcome in sorted(probabilities):
        key = ",".join(f"{number:02d}" for number in outcome)
        digest.update(key.encode("ascii"))
        digest.update(b"\t")
        digest.update(probabilities[outcome].hex().encode("ascii"))
        digest.update(b"\n")

    return {
        "verification_scope": "STRUCTURAL_ONLY_UNAUTHENTICATED",
        "outcome_count": len(probabilities),
        "expected_outcome_count": UNIVERSE_SIZE,
        "unique_outcome_count": len(actual),
        "probability_mass": total_mass,
        "mass_tolerance": tolerance,
        "canonical_sha256": digest.hexdigest(),
        "statistical_inputs_authenticated": False,
        "evidence_gates_authenticated": False,
        "independent_custody_verified": False,
        "edge_certified": False,
        "promotion_authorized": False,
    }
