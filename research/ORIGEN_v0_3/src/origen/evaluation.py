"""Paired log-score summary over caller-ordered observations.
This module reports statistical candidates only. It cannot certify provenance,
custody, preregistration authenticity, or predictive edge.
"""
from __future__ import annotations
from math import log, isfinite
from typing import Iterable
from .multiplicity import holm_bonferroni

def chronological_split(n: int, warmup: int, evaluation_size: int | None = None) -> dict:
    if n < 0 or warmup < 0 or warmup > n: raise ValueError("invalid_split_dimensions")
    end=n if evaluation_size is None else warmup+evaluation_size
    if end>n or (evaluation_size is not None and evaluation_size<0): raise ValueError("evaluation_window_out_of_range")
    return {"warmup_indices":list(range(warmup)),"evaluation_indices":list(range(warmup,end)),
            "unused_future_indices":list(range(end,n)),"chronology_preserved":True}

def rolling_origin_folds(n: int, initial_train: int, horizon: int, step: int | None = None) -> list[dict]:
    if n<1 or initial_train<1 or horizon<1 or initial_train>=n: raise ValueError("invalid_rolling_origin_dimensions")
    step=horizon if step is None else step
    if step<1: raise ValueError("step_must_be_positive")
    folds=[]; train_end=initial_train
    while train_end<n:
        test_end=min(n,train_end+horizon)
        folds.append({"train_indices":list(range(0,train_end)),"test_indices":list(range(train_end,test_end)),
                      "train_end_exclusive":train_end,"test_end_exclusive":test_end})
        train_end+=step
    return folds

UNIFORM_EXACT5_PROBABILITY = 1.0 / 98280.0
EXACT5_LOG_E_THRESHOLD = log(20.0)


def evaluate_log_scores(
    observations: Iterable[dict],
    *,
    protocol_status: str,
    family_p_values: dict[str, float],
    primary_test_id: str,
    gates: dict,
    exact5_max_log_e_value: float | None = None,
    min_observations: int = 100,
    alpha: float = 0.05,
) -> dict:
    """Evaluate paired Exact5 log scores without a distribution-free sign test.

    Positive-log-lift frequency is descriptive only: for a normalized,
    non-uniform alternative, P_uniform(log(q(S)/p0(S)) > 0) need not equal 1/2.
    This evaluator always returns RESEARCH_ONLY_UNVERIFIED_INPUTS.
    """
    rows = list(observations)
    if not rows:
        raise ValueError("no_observations")
    if (not isinstance(min_observations, int) or isinstance(min_observations, bool)
            or min_observations < 1):
        raise ValueError("min_observations_must_be_positive_integer")
    if not isinstance(gates, dict):
        raise ValueError("gates_must_be_a_mapping")
    if not isinstance(family_p_values, dict) or not family_p_values:
        raise ValueError("family_p_values_must_be_a_nonempty_mapping")
    if not isinstance(primary_test_id, str) or not primary_test_id:
        raise ValueError("primary_test_id_must_be_nonempty_string")
    if not isinstance(protocol_status, str):
        raise ValueError("protocol_status_must_be_string")
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float)) or not isfinite(alpha) or not 0 < alpha < 1:
        raise ValueError("alpha_must_be_finite_and_between_0_and_1")
    if primary_test_id not in family_p_values:
        raise ValueError("primary_test_missing_from_full_hypothesis_family")

    lifts = []
    for index, row in enumerate(rows):
        try:
            raw_p_alt = row["p_alt"]
            raw_p_null = row["p_null"]
            if isinstance(raw_p_alt, bool) or isinstance(raw_p_null, bool):
                raise ValueError("boolean_probability")
            p_alt = float(raw_p_alt)
            p_null = float(raw_p_null)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"invalid_probability_at_row_{index}") from exc
        if not (isfinite(p_alt) and 0.0 < p_alt <= 1.0):
            raise ValueError(f"alternative_probability_must_be_finite_and_in_(0,1]_at_row_{index}")
        if not (isfinite(p_null) and p_null > 0.0 and p_null <= 1.0):
            raise ValueError(f"null_probability_must_be_finite_and_in_(0,1]_at_row_{index}")
        if p_null != UNIFORM_EXACT5_PROBABILITY:
            raise ValueError(f"null_probability_must_equal_exact_uniform_1_over_98280_at_row_{index}")
        lifts.append(log(p_alt) - log(UNIFORM_EXACT5_PROBABILITY))

    adjusted = holm_bonferroni(dict(family_p_values), alpha)
    primary = adjusted["results"][primary_test_id]
    n = len(lifts)
    positive = sum(value > 0.0 for value in lifts)
    negative = sum(value < 0.0 for value in lifts)
    ties = n - positive - negative
    mean_lift = sum(lifts) / n
    ordered = sorted(lifts)
    median_lift = ordered[n // 2] if n % 2 else (ordered[n // 2 - 1] + ordered[n // 2]) / 2.0

    required = {
        "preregistered",
        "untouched_prospective",
        "independent_custody",
        "data_integrity_pass",
        "two_prospective_outputs",
        "pmf_custody_verified",
        "complete_target_ledger",
        "official_modality_verified",
        "preclose_snapshot_verified",
    }
    missing_gates = sorted(required - set(gates))
    failed_gates = sorted(key for key in required if gates.get(key) is not True)

    e_value_valid = (
        isinstance(exact5_max_log_e_value, (int, float))
        and not isinstance(exact5_max_log_e_value, bool)
        and isfinite(exact5_max_log_e_value)
        and exact5_max_log_e_value >= EXACT5_LOG_E_THRESHOLD
    )
    if not e_value_valid:
        failed_gates.append("exact5_anytime_e_value_ge_20")

    research_screen_passed = (
        n >= min_observations
        and mean_lift > 0.0
        and primary["reject"]
        and not missing_gates
        and not failed_gates
        and protocol_status == "PREREGISTERED"
    )
    provenance_gates = {
        "independent_custody",
        "data_integrity_pass",
        "pmf_custody_verified",
        "complete_target_ledger",
        "official_modality_verified",
        "preclose_snapshot_verified",
    }
    provenance_blocked = any(gates.get(key) is not True for key in provenance_gates)
    # Every input that could make the screen pass is supplied by the caller.
    # This module has no authenticated evidence bundle or verifier capability.
    # Therefore it must never emit a candidate/signal state from these inputs.
    state = "RESEARCH_ONLY_UNVERIFIED_INPUTS"
    research_screen_status = (
        "CALLER_ASSERTIONS_PASS_REQUIRES_EXTERNAL_AUDIT"
        if research_screen_passed and not provenance_blocked
        else "CALLER_ASSERTIONS_DO_NOT_PASS"
    )

    return {
        "state": state,
        "research_screen_status": research_screen_status,
        "statistical_inputs_authenticated": False,
        "evidence_gates_authenticated": False,
        "edge_certified": False,
        "promotion_authorized": False,
        "n": n,
        "min_observations": min_observations,
        "mean_log_lift": mean_lift,
        "median_log_lift": median_lift,
        "positive_log_lift_rate": positive / n,
        "positive_count": positive,
        "negative_count": negative,
        "ties": ties,
        "caller_supplied_primary_holm": primary,
        "caller_supplied_p_value_multiplicity": adjusted,
        "exact5_max_log_e_value": exact5_max_log_e_value,
        "exact5_log_threshold": EXACT5_LOG_E_THRESHOLD,
        "caller_asserted_exact5_threshold_20_crossed": e_value_valid,
        "caller_asserted_gates_missing": missing_gates,
        "caller_asserted_gates_failed": sorted(set(failed_gates)),
        "protocol_status": protocol_status,
        "interpretation": (
            "Positive-log-lift frequency is descriptive, not a sign-test p-value. "
            "The null is fixed at exactly 1/98280. All p-values, e-values, probabilities, "
            "protocol labels and evidence gates "
            "are caller-supplied assertions. A passing screen is not a statistical "
            "finding until independently recomputed from authenticated source data. "
            "This function always emits RESEARCH_ONLY_UNVERIFIED_INPUTS and never "
            "certifies an edge or authorizes promotion."
        ),
    }
