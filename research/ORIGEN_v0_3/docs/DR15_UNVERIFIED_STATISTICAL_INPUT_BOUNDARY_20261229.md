# DR-15 — Unverified Statistical Input Boundary

**Date:** 2026-12-29  
**Audited base:** `ac379011e59bde1fc687fc2f620f965895f7f8ec`  
**Remediation branch:** `research/origen-dr14-cli-evalue-fix`  
**Scope:** ORIGEN v0.3 scoring evaluator and its CLI consumer.

## Finding

The evaluator accepts the following values from its caller:

- per-observation `p_alt` and `p_null`;
- the complete `family_p_values` mapping and `primary_test_id`;
- `exact5_max_log_e_value`;
- `protocol_status`;
- nine evidence-gate booleans.

The module checks basic numeric shape and computes descriptive log-lift summaries and a Holm adjustment over the supplied p-values. It does not derive the supplied p-values from a declared sampling model, derive the e-value from a sequential test process, authenticate the protocol status, validate the truth of gate booleans, authenticate the origin of probabilities, prove PMF normalization, or verify chronology and prequential generation.

Consequently, a caller can fabricate inputs that make the former `STATISTICAL_SIGNAL_REQUIRES_EXTERNAL_AUDIT` screen pass. That was a **false-candidate / overstatement risk**, not evidence that an institutional trust gate or model-promotion path had been bypassed. The evaluator already returned `edge_certified=false` and `promotion_authorized=false`.

## Remediation

The evaluator now:

1. Always returns `state=RESEARCH_ONLY_UNVERIFIED_INPUTS`.
2. Exposes a separate `research_screen_status` that describes only whether caller assertions satisfy the diagnostic conditions; a passing value explicitly requires external audit.
3. Emits `statistical_inputs_authenticated=false` and `evidence_gates_authenticated=false`.
4. Keeps `edge_certified=false` and `promotion_authorized=false`.
5. Labels adjusted p-values, e-values, and gate results as caller-supplied/asserted in the output keys.
6. Rejects booleans where numeric probabilities, p-values, or alpha are expected; rejects malformed hypothesis-family mappings and non-string hypothesis IDs.
7. Retains the CLI forwarding fix for `exact5_max_log_e_value`, without representing the value as authenticated.

The README now states that the evaluator does not verify chronological ordering or prequential generation. The example JSON contains all nine gate fields and the e-value field, with non-passing placeholder values.

## Consumer review

Within the reviewed ORIGEN v0.3 source tree, the CLI is the identified consumer of `evaluate_log_scores`; it serializes the result as JSON. No separate in-tree promotion consumer of this evaluator output was identified in this bounded review. This does not establish what external scripts, dashboards, or downstream systems may do with the JSON.

## Regression coverage added

- CLI forwards the e-value field.
- A fully passing set of caller assertions still cannot produce a candidate/signal state.
- Missing/false caller assertions remain research-only.
- Boolean probabilities are rejected.
- Boolean p-values are rejected.
- Boolean alpha and e-values are rejected as valid threshold evidence.
- Non-string hypothesis IDs are rejected.
- Non-mapping hypothesis families are rejected.

These tests are added to the isolated ORIGEN unittest suite. CI status on the final PR head is the acceptance authority; no test is reported as passing until GitHub Actions completes successfully.

## Residual blockers

This change does **not** create an authenticated evidence provider. A future institutional evaluation path still requires independently provisioned trust anchors, authenticated custodian identity and role delegation, trusted timestamps and revocation state, signed/sealed PMFs, complete immutable target ledger, verified official modality, pre-close snapshots, and independent reproduction of statistical tests from authenticated source bytes.

Until those components exist and are integrated transactionally, this evaluator remains diagnostic only. It must not be used to claim a Chispazo edge, select/promote V294 replacements, or authorize prospective deployment.

## Non-interference

No canonical draw history, V294 parameterization, V264/V265/V266 artifact, or main-branch state is changed by this remediation.
