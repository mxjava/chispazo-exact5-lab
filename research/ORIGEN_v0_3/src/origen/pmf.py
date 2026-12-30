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
MAX_MASS_TOLERANCE = 1e-9

CanonicalPMFEntries = tuple[tuple[tuple[int, int, int, int, int], float], ...]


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


def canonicalize_exact5_pmf_structure(
    entries: Iterable[tuple[object, object]],
    *,
    mass_tolerance: float = DEFAULT_MASS_TOLERANCE,
) -> tuple[CanonicalPMFEntries, dict]:
    """Materialize and validate a complete Exact5 PMF in one pass.

    The returned immutable entries are the exact binary64 probabilities and
    canonical outcome tuples used for the digest. Downstream scoring must use
    these entries, never revisit caller-supplied objects.
    """
    if isinstance(mass_tolerance, bool) or not isinstance(mass_tolerance, Real):
        raise ValueError("mass_tolerance_must_be_finite_nonnegative_number")
    try:
        tolerance = float(mass_tolerance)
    except (OverflowError, ValueError) as exc:
        raise ValueError("mass_tolerance_must_be_finite_nonnegative_number") from exc
    if not isfinite(tolerance) or tolerance < 0 or tolerance > MAX_MASS_TOLERANCE:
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
        if raw_probability > 0 and probability == 0.0:
            raise ValueError(f"positive_probability_underflow_at_{index}")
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

    try:
        total_mass = fsum(probabilities[outcome] for outcome in sorted(probabilities))
    except OverflowError as exc:
        raise ValueError("pmf_probability_mass_overflow") from exc
    if not isfinite(total_mass) or abs(total_mass - 1.0) > tolerance:
        raise ValueError("pmf_probability_mass_does_not_sum_to_one")

    canonical_entries = tuple(
        (outcome, probabilities[outcome]) for outcome in sorted(probabilities)
    )
    digest = sha256()
    for outcome, probability in canonical_entries:
        key = ",".join(f"{number:02d}" for number in outcome)
        digest.update(key.encode("ascii"))
        digest.update(b"\t")
        digest.update(probability.hex().encode("ascii"))
        digest.update(b"\n")

    report = {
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
    return canonical_entries, report


def validate_exact5_pmf_structure(
    entries: Iterable[tuple[object, object]],
    *,
    mass_tolerance: float = DEFAULT_MASS_TOLERANCE,
) -> dict:
    """Validate a complete Exact5 PMF and return its canonical SHA-256."""
    _, report = canonicalize_exact5_pmf_structure(
        entries, mass_tolerance=mass_tolerance
    )
    return report

def bind_exact5_pmf_to_target(
    structural_report: dict,
    *,
    target_id: str,
    protocol_sha256: str,
    model_sha256: str,
) -> dict:
    """Create a canonical content binding; this is not a signature or receipt.

    The binding prevents accidental cross-association when the binding digest
    is checked later. It does not authenticate any identifier or establish
    who created the PMF, when it was sealed, or whether it preceded draw close.
    """
    if not isinstance(structural_report, dict):
        raise ValueError("structural_report_must_be_a_mapping")
    if structural_report.get("verification_scope") != "STRUCTURAL_ONLY_UNAUTHENTICATED":
        raise ValueError("pmf_structural_validation_required")
    if structural_report.get("outcome_count") != UNIVERSE_SIZE:
        raise ValueError("pmf_complete_universe_required")
    pmf_digest = structural_report.get("canonical_sha256")
    if not isinstance(pmf_digest, str) or len(pmf_digest) != 64:
        raise ValueError("invalid_pmf_sha256")

    identifiers = {
        "target_id": target_id,
        "protocol_sha256": protocol_sha256,
        "model_sha256": model_sha256,
    }
    for field, value in identifiers.items():
        if not isinstance(value, str) or not value or value.strip() != value:
            raise ValueError(f"{field}_must_be_nonempty_canonical_string")

    for field, value in (
        ("protocol_sha256", protocol_sha256),
        ("model_sha256", model_sha256),
        ("pmf_sha256", pmf_digest),
    ):
        if (len(value) != 64
                or any(character not in "0123456789abcdef" for character in value)):
            raise ValueError(f"{field}_must_be_lowercase_sha256")

    envelope = {
        "schema": "ORIGEN_EXACT5_PMF_BINDING_V1",
        "target_id": target_id,
        "protocol_sha256": protocol_sha256,
        "model_sha256": model_sha256,
        "pmf_sha256": pmf_digest,
        "outcome_count": UNIVERSE_SIZE,
    }
    import json
    canonical = json.dumps(
        envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")
    return {
        "binding_scope": "CONTENT_BINDING_ONLY_UNAUTHENTICATED",
        "binding": envelope,
        "canonical_binding_utf8": canonical.decode("ascii"),
        "binding_sha256": sha256(canonical).hexdigest(),
        "producer_authenticated": False,
        "trusted_timestamp_verified": False,
        "custody_verified": False,
        "target_close_order_verified": False,
        "edge_certified": False,
        "promotion_authorized": False,
    }


def verify_exact5_pmf_binding(
    binding_report: dict,
    *,
    expected_target_id: str,
    expected_protocol_sha256: str,
    expected_model_sha256: str,
    expected_pmf_sha256: str,
) -> dict:
    """Recompute a content binding against expected identifiers.

    A successful result proves only that supplied bytes and expected strings
    agree. It does not authenticate the origin or truth of those strings.
    """
    if not isinstance(binding_report, dict):
        raise ValueError("binding_report_must_be_a_mapping")
    if binding_report.get("binding_scope") != "CONTENT_BINDING_ONLY_UNAUTHENTICATED":
        raise ValueError("content_binding_report_required")
    envelope = binding_report.get("binding")
    if not isinstance(envelope, dict):
        raise ValueError("binding_envelope_must_be_a_mapping")

    expected = {
        "schema": "ORIGEN_EXACT5_PMF_BINDING_V1",
        "target_id": expected_target_id,
        "protocol_sha256": expected_protocol_sha256,
        "model_sha256": expected_model_sha256,
        "pmf_sha256": expected_pmf_sha256,
        "outcome_count": UNIVERSE_SIZE,
    }
    for field, value in expected.items():
        if envelope.get(field) != value:
            raise ValueError(f"binding_mismatch:{field}")
    if set(envelope) != set(expected):
        raise ValueError("binding_envelope_has_unexpected_fields")

    import json
    canonical = json.dumps(
        envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")
    digest = sha256(canonical).hexdigest()
    if binding_report.get("canonical_binding_utf8") != canonical.decode("ascii"):
        raise ValueError("canonical_binding_bytes_mismatch")
    if binding_report.get("binding_sha256") != digest:
        raise ValueError("binding_digest_mismatch")

    return {
        "binding_content_verified": True,
        "verification_scope": "CONTENT_BINDING_ONLY_UNAUTHENTICATED",
        "producer_authenticated": False,
        "trusted_timestamp_verified": False,
        "custody_verified": False,
        "target_close_order_verified": False,
        "edge_certified": False,
        "promotion_authorized": False,
    }
