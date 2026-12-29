# DR-17 — Sequential E-Process Reconstruction Contract

**Status:** PROPOSED / DESIGN ONLY / NOT IMPLEMENTED / NOT VALIDATED  
**Parent:** ORIGEN DR-16 structural PMF verifier  
**Base evidence commit:** `d0361199da89fbc176bc88ad21e3020c8b6ac1c1`  
**Purpose:** define a reproducible, adversarially testable reconstruction of the full anytime-valid evidence path.  
**Non-goal:** this contract does not establish a Chispazo predictive edge, authenticate evidence, or authorize model promotion.

## 1. Defect addressed

DR-15 correctly demoted `exact5_max_log_e_value` to a caller-supplied assertion. DR-16 validates the structure and content binding of a complete Exact5 PMF, but does not reconstruct a sequential process.

A terminal scalar cannot establish that:
- every forecast was fixed before its target draw closed;
- the forecast used for a target is the one actually sealed for that target;
- outcomes and targets were included in their complete chronological order;
- bets were predictable with respect to the information available before each outcome;
- no target, model, branch, restart, or look was selectively omitted;
- the claimed null is the registered null for the correct draw modality.

DR-17 specifies the independent reconstruction required to replace that scalar assertion. No terminal e-value supplied by a producer or caller is authoritative.

## 2. Statistical object and null

For Exact5 unordered outcomes:
[
\Omega=\{S\subseteq\{1,\ldots,28\}:|S|=5\},\qquad |\Omega|=98{,}280.
]

For target (t), let:
- (Y_t\in\Omega) be the realized official outcome;
- (Q_t(S)\) be the forecast PMF sealed for target (t);
- (P_{0,t}(S)\) be the preregistered null PMF for target (t).

For the fixed uniform Exact5 null:
[
P_{0,t}(S)=1/98{,}280\quad\text{for every }S\in\Omega.
]

The primary single-model likelihood-ratio increment is:
[
R_t=\frac{Q_t(Y_t)}{P_{0,t}(Y_t)}.
]
The cumulative process is:
[
E_0=1,\qquad E_t=\prod_{i=1}^{t}R_i,
\qquad \log E_t=\sum_{i=1}^{t}\left[\log Q_i(Y_i)-\log P_{0,i}(Y_i)\right].
]

Under the registered conditional null and a forecast (Q_t) that is predictable (fixed using only information available before (Y_t)), the likelihood-ratio process is a nonnegative test martingale and hence an e-process. For the i.i.d. uniform null, (P_{0,t}) is the uniform PMF above. If the null is not conditionally uniform or independence is not part of the registered null, the verifier MUST use the preregistered conditional (P_{0,t}); it MUST NOT silently reuse (1/98{,}280).

This guarantee is conditional on the statistical null and predictability assumptions. It is not a claim that the assumptions hold for a particular physical draw or data source.

## 3. Preregistration requirements

Before the first eligible target, the protocol MUST freeze and independently register:
1. Game and draw modality (including an explicit distinction between *De las Tres* and *Clásico*).
2. Target-ledger rule, target IDs, expected sequence, timezone, close-time semantics and treatment of cancellations/corrections.
3. Null family (P_{0,t}), including whether draws are assumed conditionally uniform and independent.
4. Forecast producer, model/build/configuration digest and the rule that produces each complete (Q_t).
5. The exact target-to-forecast binding and pre-close sealing requirement.
6. Primary e-process, any model-mixture weights, alpha threshold, stopping rule and minimum evidence horizon.
7. Complete hypothesis/search family and multiplicity allocation for any additional processes.
8. Rules for missing, late, invalid, quarantined and corrected targets.
9. Numerical representation and handling of zero probabilities.
10. Independent verifier version and required evidence roles.

The two daily draw modalities MUST be treated as distinct target sequences unless a preregistered joint process explicitly defines their filtration, null and target ordering. A model or process selected after inspecting outcomes cannot be retroactively treated as preregistered.

## 4. Per-target evidence record

Each target record MUST bind, at minimum:
- immutable target ID, game and draw modality;
- sequence index and official draw identifier;
- scheduled close, independently evidenced actual close and canonical UTC timestamps;
- protocol digest and model/build/configuration digest;
- complete PMF artifact digest and DR-16 structural-validation report;
- independent pre-close custody receipt for the exact PMF bytes;
- official outcome bytes/digest, source identity, draw ID and modality;
- independent outcome acquisition/custody receipt;
- verifier-computed (Q_t(Y_t)), (P_{0,t}(Y_t)), (R_t), log increment and cumulative log wealth;
- failure, quarantine, correction or exclusion reason codes.

The PMF digest, target ID, protocol digest and model digest MUST match the DR-16 binding. A caller-provided PMF digest alone is not proof that the bytes were sealed before close.

## 4A. Official outcome authority boundary

The repository's official-provenance baseline records that Chispazo Regulation Article 8 identifies the result recorded in the official act under Article 15 as the official result; website and result-mask publications are informational, and the act prevails if they conflict. Therefore an official Lotería Nacional results page, PDF mask, screenshot, or historical CSV MUST NOT be silently promoted to the authoritative outcome record for an institutional evidence claim.

The existing source-discovery note also records that the first-party historical CSV endpoint was located but its original response bytes were not captured, its schema/modality field was not verified, and no authenticated Classic-only sequence manifest was established. A schedule-based inference from the 15:00 and 21:00 draw times is not a substitute for row-level modality evidence.

Consequences for DR-17:
- An outcome adapter may ingest public pages/masks as corroborating informational evidence, but must label them as such.
- A fully authenticated outcome record requires the relevant official act (or an independently authenticated official record explicitly authorized to stand in for it), the draw ID, modality, five-number result, source custody and a verified signer/authority chain.
- If the act or a legally/operationally authorized substitute is unavailable, the target outcome status is `INCOMPLETE_OFFICIAL_AUTHORITY`; the verifier MUST NOT report `VERIFIED`.
- The public historical CSV cannot populate a trusted target ledger until exact source bytes are captured, its modality semantics are verified, and the complete sequence is independently reconciled.

Repository evidence:
- `docs/CHISPAZO_OFFICIAL_PROVENANCE_BASELINE_20261121.md`
- `docs/OFFICIAL_CLASSIC_SEQUENCE_SOURCE_DISCOVERY_20261123.md`
- Lotería Nacional Chispazo regulation: https://www.loterianacional.gob.mx/documentos/legal/reglamentojuegos/Reforma-Reg-Chispazo-marzo-2012.pdf
- SEGOB/SIDOF 2012 amendment: https://sidof.segob.gob.mx/notas/docFuente/5236917

This is a source-authority boundary, not legal advice and not proof that the required official act is currently accessible to the project.

## 5. Predictability and chronology

For every target (t), independent evidence MUST establish:
[
\text{protocol registration}
<\text{forecast creation}
\leq\text{forecast custody}
<\text{target close}
<\text{official outcome publication}
\leq\text{outcome custody}
<\text{evaluation}.
]

The verifier MUST validate the source and trust chain for each timestamp. Local wall-clock values, file modification times, self-signed producer receipts and caller booleans are not trusted timestamps.

The verifier MUST reject:
- a forecast created, changed, or sealed at/after close;
- a forecast whose custody receipt does not bind the exact PMF digest;
- an outcome acquired before the registered publication event without a valid correction explanation;
- ambiguous timezone, non-monotone chronology or clock rollback;
- a target or forecast replayed against another draw ID or modality;
- an outcome-dependent forecast update or bet;
- a sequence index that is duplicated, skipped, reordered or detached from the complete target ledger.

A sequential list supplied only by the forecast producer is insufficient. The verifier must reconcile it against the independently registered target ledger and retain missing, late, quarantined and excluded targets in the report.

## 6. Numerical reconstruction

The verifier MUST derive each increment from the sealed PMF and authenticated outcome. It MUST NOT accept caller-supplied (R_t), log increments, cumulative wealth, crossing time or terminal e-value as authoritative.

Requirements:
- Recompute PMF structural validity and digest using DR-16 rules or verify a trusted DR-16 report bound to the exact bytes.
- Look up the probability of the exact observed unordered five-set; do not use line rankings, top-k coverage, unnormalized scores or a different outcome representation.
- Recompute the null probability from the registered null specification.
- Use log-space accumulation to avoid product overflow/underflow.
- Do not clip zero probabilities, replace them with epsilon, smooth them after seeing outcomes, or drop a zero-loss target.
- If (Q_t(Y_t)=0), the increment is zero and the cumulative e-process becomes zero ((\log E_t=-\infty)); it remains zero for the remainder of that process. Report this as a protocol-visible absorbing event, not a missing value.
- Reject NaN, infinity, negative mass, invalid null mass, non-normalized PMFs and non-finite arithmetic not covered by an explicitly specified exact representation.
- Preserve the canonical binary64 PMF semantics from DR-16. Any higher-precision alternative must be separately versioned and preregistered; it cannot silently change an already sealed PMF.

The report MUST contain every per-target increment and cumulative value, not just the maximum or final value.

## 7. Anytime-valid threshold and stopping

For a single registered process with type-I error level (\alpha\), the registered crossing boundary is (1/\alpha). For example, (\alpha=0.05) corresponds to (E_t\geq20), equivalently (\log E_t\geq\log20).

The verifier MUST recompute the first crossing time from the complete ordered path. It MUST report:
- whether the boundary was crossed;
- the first crossing target and sequence index;
- the full path up to and after crossing;
- whether the registered stopping rule was followed;
- all registered looks, resets and restarts;
- whether a crossing was observed only after an unauthorized change or exclusion.

A threshold crossing is valid only for the registered process and filtration. It is not automatically an edge certification or promotion decision.

## 8. Multiple models and hypothesis families

Taking the maximum terminal e-value across unregistered models, variants, draw modalities, time windows or exploratory branches does not preserve the single-process guarantee.

Permitted approaches MUST be preregistered:
- a fixed, nonnegative, sum-to-one mixture of registered e-processes, with weights fixed before outcomes; or
- a registered multiplicity/alpha allocation with a separately reconstructed process for each hypothesis.

The verifier MUST reconstruct every registered process and the full search ledger. It MUST reject post-hoc mixture weights, selecting the best process after observing results without valid allocation, undisclosed variants, selective stopping, and unregistered restarts. A weighted mixture may be reported only when every component process and its registered weight are present and valid.

## 9. Output contract and fail-closed semantics

The future verifier report MUST include:
- status: `VERIFIED`, `REJECTED` or `INCOMPLETE`;
- process scope: single model, registered mixture or registered family;
- protocol, target-ledger, model and PMF-bundle digests;
- expected, received, valid, missing, late, quarantined, corrected and excluded target counts;
- per-target timestamps and trust-receipt identifiers;
- per-target (Q_t(Y_t)), (P_{0,t}(Y_t)), increment, log increment and cumulative log wealth;
- first threshold-crossing target/time, if any;
- complete hypothesis/search ledger and any mixture weights;
- numerical method/version and verifier build digest;
- failure codes, unresolved trust dependencies and explicit limitations.

Until independent trust providers and official outcome acquisition are implemented and validated, any executable reconstruction MUST be labeled `SEQUENCE_RECOMPUTED_UNAUTHENTICATED` (or `INCOMPLETE` if inputs are absent). It MUST set:
- `statistical_inputs_authenticated=false`
- `evidence_gates_authenticated=false`
- `independent_custody_verified=false`
- `edge_certified=false`
- `promotion_authorized=false`

A successful synthetic reconstruction proves only that the arithmetic and path logic work on synthetic fixtures. It does not establish official-source authenticity, real-world chronology, custody or a Chispazo edge.

## 10. Adversarial acceptance matrix

A future implementation MUST include positive synthetic fixtures with independently known PMFs, outcomes, increments, cumulative paths, zero-probability events and crossing times. It MUST reject at least:

1. Caller-supplied terminal e-value with no full per-target path.
2. Caller-supplied increments or cumulative values that differ from recomputation.
3. Missing, duplicate, reordered or extra targets; duplicate draw IDs; cross-modality replay.
4. Missing PMF outcomes, invalid PMF, wrong PMF digest or target/protocol/model binding substitution.
5. Forecast creation/sealing at or after close, late custody, timestamp ambiguity, rollback or untrusted clock.
6. Outcome substitution, unofficial source, conflicting official records or correction without preserved history.
7. Outcome-dependent or post-close changes to PMFs, nulls, model weights or target inclusion.
8. Zero forecast probability for an observed outcome silently clipped or omitted.
9. NaN/infinite values, overflow, underflow, invalid log arithmetic or invalid null PMF.
10. Selective stopping, unregistered looks, unauthorized resets, restarts or omitted exploratory branches.
11. Post-hoc maximum over models, modalities or variants; mixture weights changed after outcomes.
12. A missing target hidden by a producer-curated target list.
13. A self-issued receipt or caller boolean presented as independent custody or trusted time.
14. A process that crosses only after an unregistered change or selective exclusion.

Tests MUST explicitly demonstrate that caller-controlled timestamps, digests, expected target lists and trust booleans do not authenticate evidence.

## 11. Implementation sequence

DR-17 MUST be implemented in separate reviewable slices:

**DR-17A — deterministic arithmetic core (synthetic only):**
- typed, schema-validated sequence records;
- recomputation of per-target likelihood-ratio increments and log wealth;
- strict ordering/duplicate/missing checks against an explicit expected target ledger;
- zero-probability absorbing behavior;
- single-process crossing-time reconstruction;
- output permanently unauthenticated.

**DR-17B — evidence binding:**
- DR-16 PMF validation and target binding integration;
- official outcome-source adapter contract;
- receipt verification interface;
- trusted timestamp and chronology verification interface;
- fail-closed integration tests using test doubles clearly marked non-production.

**DR-17C — full independent verification:**
- authenticated provider implementation and deployment evidence;
- complete target/search ledger reconciliation;
- registered mixtures and multiplicity;
- independent adversarial review and operational recovery tests.

Do not combine these slices into one claim. DR-17A passing does not imply DR-17B or DR-17C.

## 12. Current disposition

This document is a design contract only. It adds no executable e-process verifier, no official-source adapter, no trusted timestamp provider, no independent custody service and no production deployment.

Until DR-17B/DR-17C and independent review are complete, retain the research-only boundary. Do not claim 4/5 or 5/5 predictive advantage, and do not promote a model based on a reconstructed synthetic path.
