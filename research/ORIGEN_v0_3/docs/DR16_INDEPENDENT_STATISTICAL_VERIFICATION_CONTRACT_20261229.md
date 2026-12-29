# DR-16 — Independent Statistical Verification Contract

**Status:** PROPOSED / NOT IMPLEMENTED / NOT VALIDATED  
**Scope:** independent statistical-input provenance and recomputation for ORIGEN v0.3 / Exact5.  
**Non-goal:** this document does not establish predictive edge, certify a model, or authorize promotion.

## 1. Motivation and boundary

DR-15 established that the evaluation CLI accepts caller-supplied probabilities, p-values, an anytime e-value, protocol labels and gate booleans. The evaluator now labels these as unverified assertions and remains research-only. DR-16 specifies the evidence and independent recomputation required before a statistical result can be treated as verified.

A valid JSON object, passing unit test, SHA-256 digest or caller-provided boolean is not independent verification. A digest establishes byte identity relative to a trusted digest; it does not establish source authority, semantic truth, chronology or absence of leakage.

## 2. Required independent roles

The system MUST distinguish:

1. **Protocol author:** registers target definition, estimand, full hypothesis family, stopping rule, alpha allocation, null, alternative and analysis-code digest before outcomes are accessible.
2. **Forecast producer:** emits the complete PMF and forecast metadata before target close.
3. **Independent custodian:** seals protocol, PMF and trusted timestamps independently of the producer.
4. **Outcome authority:** supplies the official outcome record and modality evidence.
5. **Verifier:** independently validates signatures, custody, chronology, schema, PMF normalization, outcome identity, scoring, multiplicity and sequential evidence.

No role may self-attest to another role's required action. If independently authenticated identities or trusted timestamps are unavailable, the relevant gate remains false.

## 3. Immutable target ledger

Every forecast-target pair MUST have a unique target ID and immutable bindings to: game and draw modality; official draw identifier; scheduled close and actual publication metadata; timezone and canonical UTC timestamps; outcome-space definition; protocol ID and digest; preregistration receipt; model/build/configuration digests; PMF artifact digest and schema; producer identity; pre-close custody receipt; official outcome digest and source authority; acquisition timestamp; modality evidence; independent custody receipt; scoring result; verifier version.

Target identity MUST bind draw modality and draw identifier. Duplicate IDs, conflicting outcomes, missing targets, late forecasts or ambiguous timestamps MUST fail closed. A forecast for one draw cannot be replayed as evidence for another.

## 4. Complete Exact5 PMF contract

For unordered five-number outcomes:

\[
\Omega=\{S\subseteq\{1,\ldots,28\}:|S|=5\},\qquad |\Omega|=\binom{28}{5}=98{,}280.
\]

A complete forecast MUST contain exactly one finite probability for every element of Ω, in a canonical deterministic order. It MUST have exactly 98,280 unique outcome keys; each key must contain five distinct integers in [1,28] in canonical order; every probability must be finite and nonnegative; no key may be missing, duplicated or extra; total mass must equal one within a preregistered numerical tolerance using compensated or high-precision summation.

The digest MUST cover canonical bytes, not language-specific object serialization. It MUST be sealed before independently established target close and bound to target ID, protocol digest, model digest and custody receipt.

A sparse list of selected lines is not a complete PMF unless residual mass over every omitted outcome is explicitly defined and verified. A ranking, score or unnormalized weight vector is not a PMF. Every target in a multi-target evaluation requires its own sealed PMF; later forecasts cannot replace earlier ones.

## 5. Official outcome and modality

The verifier MUST obtain the realized outcome through an approved official-source acquisition path. It MUST verify source identity, allowed publication modality, draw ID, game modality, five distinct valid numbers, publication/acquisition timestamps, raw source bytes, digest, custody receipt, and any correction or republication history.

A screenshot, manually typed result, copied snippet or caller-supplied CSV may be retained as research material but MUST NOT satisfy official-outcome authentication without a separately approved verification path. Unavailable or conflicting official sources quarantine the target; they do not justify silent deletion or substitution.

## 6. Chronology and prequential integrity

The independently evidenced order MUST be:

protocol registration < forecast creation < forecast custody < target close < official outcome publication < outcome custody < evaluation.

The protocol and complete hypothesis family must be fixed before the first eligible outcome. Forecasts must be sealed before each target close. Outcome-dependent edits, reruns, parameter changes, selective exclusions or selective reporting are prohibited except under a preregistered exception policy.

The verifier MUST reconstruct the full target ledger, including missing, invalid, late, quarantined and excluded targets with reason codes. A producer-supplied list of only successful targets is insufficient.

## 7. Independent scoring and multiplicity

The verifier MUST recompute every reported quantity from sealed PMFs and authenticated outcomes. For target outcome y_t, it obtains p_alt,t and p_null,t for that same outcome and computes:

\[
L_t=\log p_{alt,t}-\log p_{null,t}.
\]

A zero probability assigned to an observed outcome is a protocol-defined failure or infinite-loss event; it MUST NOT be silently clipped. Numerical precision, invalid forecasts and missing-target treatment must be preregistered.

The null, alternative, primary statistic, observation unit, target inclusion rule, minimum sample size, effect threshold, confidence procedure and stopping rule MUST be fixed in advance. The verifier recomputes the complete hypothesis family and applies the registered multiplicity procedure to every attempted test, not merely the reported winner. Undisclosed exploratory branches invalidate the claimed family-wise guarantee until incorporated into an auditable search ledger and appropriately accounted for.

Retrospective fit, in-sample likelihood or post-hoc feature discovery cannot satisfy a prospective gate.

## 8. Anytime-valid evidence

A caller-supplied terminal e-value is not an anytime-valid process. The protocol MUST specify the sequential process, filtration, null, predictable betting strategy or test-martingale construction, update rule and stopping boundary before outcomes are observed.

The verifier MUST reconstruct the ordered sequence of per-target increments from authenticated PMFs and outcomes, independently recompute the cumulative e-process, and verify that each bet was measurable using information available before the corresponding outcome.

It MUST reject caller-supplied terminal e-values without the full path; post-outcome changes to bets, nulls or target inclusion; unauthorized resets; unregistered looks or parallel processes; missing or duplicate increments; reordered targets; and non-predictable bets. The crossing time for a registered threshold 1/alpha must be reproducible from the sealed sequence.

## 9. Independent custody and tamper evidence

A valid evidence bundle MUST include signed receipts from independently authenticated services for protocol registration, pre-close forecast sealing, target-close reference, official-outcome acquisition and final evaluation. Each receipt binds artifact digest, target/protocol IDs, signer identity, trusted timestamp and previous checkpoint.

A local hash chain or SQLite journal can detect accidental edits but is not an independent trust anchor. Deployment evidence MUST document key ownership, rotation, revocation, quorum, clock source, monotonic checkpointing, backup/restore behavior, fork detection and recovery. Revocation and quorum state must be checked at the transaction boundary, not only against a stale snapshot.

If a trust provider is a stub, absent, caller-controlled or unverifiable, independent custody is false. Placeholder keys, self-signed producer receipts, local wall clocks and software-only identity claims MUST NOT be represented as institutional trust.

## 10. Required verifier output

The machine-readable report MUST include verification status (VERIFIED, REJECTED or INCOMPLETE); statistical-input and evidence-gate authentication booleans; protocol, target-ledger, PMF-bundle and outcome-bundle digests; expected/received/verified/late/missing/quarantined/excluded target counts; per-target PMF coverage and normalization; chronology and custody results; recomputed per-target scores; primary statistic; full-family multiplicity result; full e-process path; verifier build digest; independent receipt identifiers; failure codes and unresolved trust dependencies.

VERIFIED is permitted only when every mandatory gate passes. INCOMPLETE is required when evidence is absent or a trust service is unavailable. REJECTED is required for contradictory, malformed, late, tampered or protocol-violating evidence. This report cannot itself authorize model promotion; promotion is a separate governed decision.

## 11. Minimum adversarial acceptance suite

A future implementation MUST reject at least:

1. Missing, duplicate or extra PMF outcomes; NaN, infinity, negative mass and non-normalized PMF.
2. PMF mutation after sealing or a digest detached from its target/protocol.
3. Forecast at/after close, clock rollback, ambiguous timestamps and replay against another draw ID or modality.
4. Caller-fabricated p-values, e-values, gate booleans, protocol status and target ledger.
5. Outcome substitution, unofficial modality, conflicting publication and silent target deletion.
6. Changed hypothesis family, undisclosed experiment branches, selective stopping and post-outcome adaptation.
7. Non-predictable betting increments, reordered/omitted e-process increments and unauthorized restarts.
8. Revoked signer, insufficient quorum, stale revocation snapshot, backup rollback, journal fork and checkpoint rollback.
9. Producer/custodian role collision and self-issued trust receipts.
10. Semantically false source records that evade byte-integrity checks, unless the independent official-source verification detects them.

Positive tests MUST include reproducible synthetic fixtures with known PMFs, outcomes, expected scores and e-process paths. Synthetic fixtures validate mechanics only; they are not real-world evidence or a Chispazo edge.

## 12. Current disposition

This is a design contract only. It adds no verifier, signing provider, trusted timestamp service, official-source adapter or production custody deployment. Until those components exist and pass independent adversarial review, retain:

- RESEARCH_ONLY_UNVERIFIED_INPUTS
- statistical_inputs_authenticated=false
- evidence_gates_authenticated=false
- edge_certified=false
- promotion_authorized=false

Do not claim 4/5 or 5/5 predictive advantage. DR-16 acceptance is not a passing statistical result; it specifies what evidence would be required to test such a claim responsibly.


## 13. Compatibility with the DR-15 executable boundary

The current DR-15 evaluator is intentionally a research-screening/reporting function, not the independent verifier described here. Its stable output state remains `RESEARCH_ONLY_UNVERIFIED_INPUTS` regardless of caller assertions. A screen whose caller-provided fields appear to satisfy the declared criteria may be labeled `CALLER_ASSERTIONS_PASS_REQUIRES_EXTERNAL_AUDIT`; this label is not a statistical finding, gate authentication, or evidence acceptance. A screen that does not satisfy those assertions is labeled `CALLER_ASSERTIONS_DO_NOT_PASS`.

Multiplicity output is explicitly namespaced as caller-supplied (for example, `caller_supplied_p_value_multiplicity`). Gate failures and e-value threshold assertions are similarly namespaced as caller assertions. Tests MUST assert these semantics and MUST NOT expect legacy states such as `BLOCKED_PROVENANCE`, `NO_EDGE_EVIDENCE`, or a candidate/signal state from this evaluator. Those legacy state expectations would incorrectly imply that unauthenticated caller input had been independently assessed.

This compatibility section documents the current boundary; it does not add or imply implementation of DR-16 verification.
