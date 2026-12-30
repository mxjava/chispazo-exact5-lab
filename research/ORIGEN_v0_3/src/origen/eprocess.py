"""Deterministic Exact5 sequential e-process reconstruction (unauthenticated).

This is the DR-17A arithmetic core. It recomputes the full likelihood-ratio
path from complete PMFs and outcomes, but does not authenticate chronology,
custody, official outcomes, or caller-supplied expected target ledgers.
"""
from __future__ import annotations

from math import isfinite, log
from numbers import Real
from typing import Iterable

from .pmf import (
    UNIVERSE_SIZE,
    _canonical_outcome,
    canonicalize_exact5_pmf_structure,
    verify_exact5_pmf_binding,
)

UNIFORM_NULL_PROBABILITY = 1.0 / UNIVERSE_SIZE
PROCESS_SCOPE = "SEQUENCE_RECOMPUTED_UNAUTHENTICATED"
_REQUIRED_RECORD_KEYS = {
    "target_id",
    "sequence_index",
    "observed_outcome",
    "pmf_entries",
    "binding_report",
}


def _validate_sha256(value: str, field: str) -> None:
    if (not isinstance(value, str) or len(value) != 64
            or any(character not in "0123456789abcdef" for character in value)):
        raise ValueError(f"{field}_must_be_lowercase_sha256")


def reconstruct_exact5_e_process(
    records: Iterable[dict],
    *,
    expected_target_ids: Iterable[str],
    protocol_sha256: str,
    model_sha256: str,
    alpha: float = 0.05,
) -> dict:
    """Recompute a single-model Exact5 likelihood-ratio e-process.

    Each record contains the complete PMF entries, observed unordered outcome,
    target ID, one-based sequence index, and DR-16 content-binding report.
    The expected target list and identifiers are caller inputs, not trusted
    evidence. Output is therefore permanently unauthenticated.
    """
    if isinstance(alpha, bool) or not isinstance(alpha, Real):
        raise ValueError("alpha_must_be_finite_and_between_0_and_1")
    try:
        alpha_value = float(alpha)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("alpha_must_be_finite_and_between_0_and_1") from exc
    if not isfinite(alpha_value) or not 0.0 < alpha_value < 1.0:
        raise ValueError("alpha_must_be_finite_and_between_0_and_1")

    _validate_sha256(protocol_sha256, "protocol_sha256")
    _validate_sha256(model_sha256, "model_sha256")

    if isinstance(expected_target_ids, (str, bytes)):
        raise ValueError("expected_target_ids_must_be_an_iterable_of_ids")
    try:
        targets = list(expected_target_ids)
    except TypeError as exc:
        raise ValueError("expected_target_ids_must_be_an_iterable_of_ids") from exc
    if not targets or any(
        not isinstance(value, str) or not value or value.strip() != value
        for value in targets
    ):
        raise ValueError("expected_target_ids_must_be_nonempty_canonical_strings")
    if len(set(targets)) != len(targets):
        raise ValueError("expected_target_ids_must_be_unique")

    try:
        rows = list(records)
    except TypeError as exc:
        raise ValueError("records_must_be_an_iterable") from exc
    if len(rows) != len(targets):
        raise ValueError("target_ledger_cardinality_mismatch")

    boundary = log(1.0 / alpha_value)
    cumulative_log_wealth = 0.0
    first_crossing = None
    maximum_log_wealth = float("-inf")
    maximum_target_id = None
    maximum_sequence_index = None
    path = []

    for position, (record, expected_target_id) in enumerate(zip(rows, targets), start=1):
        if not isinstance(record, dict) or set(record) != _REQUIRED_RECORD_KEYS:
            raise ValueError(f"record_schema_mismatch_at_sequence_{position}")
        if record["target_id"] != expected_target_id:
            raise ValueError(f"target_order_or_identity_mismatch_at_sequence_{position}")
        sequence_index = record["sequence_index"]
        if (isinstance(sequence_index, bool) or not isinstance(sequence_index, int)
                or sequence_index != position):
            raise ValueError(f"sequence_index_mismatch_at_sequence_{position}")

        outcome = _canonical_outcome(record["observed_outcome"])
        try:
            canonical_entries, structural = canonicalize_exact5_pmf_structure(
                record["pmf_entries"]
            )
        except TypeError as exc:
            raise ValueError(f"pmf_entries_must_be_iterable_at_sequence_{position}") from exc
        verify_exact5_pmf_binding(
            record["binding_report"],
            expected_target_id=expected_target_id,
            expected_protocol_sha256=protocol_sha256,
            expected_model_sha256=model_sha256,
            expected_pmf_sha256=structural["canonical_sha256"],
        )
        # Score only the immutable values that were validated and hashed.
        # Never reconvert or re-iterate caller-owned PMF objects here.
        probability_by_outcome = dict(canonical_entries)
        if outcome not in probability_by_outcome:
            raise ValueError(f"observed_outcome_missing_from_pmf_at_sequence_{position}")
        forecast_probability = probability_by_outcome[outcome]
        if forecast_probability == 0.0:
            log_increment = float("-inf")
            cumulative_log_wealth = float("-inf")
        else:
            log_increment = log(forecast_probability) - log(UNIFORM_NULL_PROBABILITY)
            if cumulative_log_wealth != float("-inf"):
                cumulative_log_wealth += log_increment

        if cumulative_log_wealth > maximum_log_wealth:
            maximum_log_wealth = cumulative_log_wealth
            maximum_target_id = expected_target_id
            maximum_sequence_index = position

        crossed = cumulative_log_wealth >= boundary
        if crossed and first_crossing is None:
            first_crossing = {
                "target_id": expected_target_id,
                "sequence_index": position,
                "cumulative_log_e_value": cumulative_log_wealth,
            }
        path.append({
            "target_id": expected_target_id,
            "sequence_index": position,
            "observed_outcome": list(outcome),
            "forecast_probability": forecast_probability,
            "null_probability": UNIFORM_NULL_PROBABILITY,
            "likelihood_ratio_increment": (
                forecast_probability / UNIFORM_NULL_PROBABILITY
            ),
            "log_e_increment": log_increment,
            "cumulative_log_e_value": cumulative_log_wealth,
            "threshold_crossed": crossed,
        })

    return {
        "status": PROCESS_SCOPE,
        "process_type": "SINGLE_MODEL_LIKELIHOOD_RATIO_TEST_MARTINGALE",
        "null": "IID_UNIFORM_EXACT5_1_OVER_98280",
        "alpha": alpha_value,
        "log_threshold": boundary,
        "target_count": len(path),
        "first_crossing": first_crossing,
        "maximum_log_e_value": maximum_log_wealth,
        "maximum_at": (
            None if maximum_target_id is None else {
                "target_id": maximum_target_id,
                "sequence_index": maximum_sequence_index,
            }
        ),
        "final_log_e_value": cumulative_log_wealth,
        "path": path,
        "statistical_inputs_authenticated": False,
        "evidence_gates_authenticated": False,
        "independent_custody_verified": False,
        "official_outcomes_authenticated": False,
        "chronology_verified": False,
        "edge_certified": False,
        "promotion_authorized": False,
        "limitations": [
            "expected_target_ids_and_identifiers_are_caller_supplied",
            "PMF_content_binding_is_not_a_signature_or_trusted_timestamp",
            "outcomes_are_not_authenticated_by_this_function",
            "predictability_and_conditional_null_assumptions_are_not_verified",
            "this_is_arithmetic_reconstruction_only_not_edge_certification",
        ],
    }
