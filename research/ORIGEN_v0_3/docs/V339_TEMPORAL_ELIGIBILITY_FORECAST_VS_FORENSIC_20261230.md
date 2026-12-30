# V339 — Temporal Eligibility Split: Pre-Close Forecast vs Post-Close Forensic Audit (2026-12-30)

## Executive finding

The current electronic-draw procedure SGVO-PRO-05 revision 39 sequences the sales close before the sphere weighing activity. The per-draw weight strip and the individual sphere masses therefore cannot be presumed available to a player before ticket sales close. The correct treatment is to create two distinct evidence-use tracks:

1. **Forecast-eligible evidence:** information demonstrably available and sealed no later than the betting cutoff. Only this can be used to generate and evaluate a prospective line set that a player could actually purchase.
2. **Forensic-only physical evidence:** measurements and identifiers recorded after sales close but before the draw. These can support a retrospective audit of whether physical characteristics were associated with outcomes, but cannot be presented as a pre-close predictive edge.

3. **Outcome/post-draw evidence:** CS-11, Acta, winning reports, edited recording and post-draw records. These establish outcome and provenance, not predictor inputs.

This split preserves the existing fail-closed pre-close contract and avoids treating post-close weighing data as forecast inputs. It does not establish a physical bias or improve prospective picks.

## 1. Primary timing basis

Current electronic-draw procedure:
https://www.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf

Official current Normateca listing identifies SGVO-PRO-05 revision 39, last updated 20-Mar-2026.

The draw sequence in the procedure is:
1. Confirm draw and equipment/set identity.
2. SICAL closes sales and the closing sumario records closed status/time and sales totals.
3. Sphere weighing activity follows; individual sphere measurements and the weight strip are captured.
4. Accepted spheres are loaded and the electronic draw is executed.
5. CS-11 captures/verifies the winning numbers and result evidence is attached to the Acta.

The current procedure also indicates that if the measured set fails its permitted weight control, the set is changed and weighed again. Thus the first confirmed set before close may not be the final set used; the final set and every replacement require their actual timestamps and custody.

Because the procedure places the close before the weight measurement, a measurement timestamp after close is not forecast eligible. No row can be marked forecast eligible merely because it is dated before the winning extraction or appears in the final Acta.

## 2. Eligibility classes

| Class | Definition | Allowed research use | Prohibited use |
|---|---|---|---|
| F0_PRE_CLOSE | Authentic source existed and was available no later than the ticket cutoff; timestamp/receipt independently verified | Prospective forecast and prospective evaluation | None beyond preregistered features and cutoff |
| F1_POST_CLOSE_PRE_DRAW | Source created after sales cutoff but before physical extraction | Retrospective forensic fairness/mechanism audit | Bet selection or claimed pre-close prediction |
| F2_POST_DRAW | Created during/after extraction, such as CS-11, Acta, winner mask, edited draw video | Outcome validation, chain-of-custody and incident analysis | Predictor variable |
| F3_UNKNOWN_TIME | Time zone, creation time, ingestion time or availability time cannot be established | Quarantine and metadata research | Forecasting or evidentiary bias claim |

Availability time is not just a timestamp printed on a form. It must be bound to original bytes, custodian/receipt evidence and a trustworthy clock. A file written after cutoff but bearing the date of the draw is not F0.

## 3. Existing ORIGEN contract — keep it strict

The repository's `physical_intake.py` and `PHYSICAL_SPHERE_INTAKE_VALIDATOR_V1.md` require assignment, measurement and number mapping to be strictly before the sales-close cutoff for forecast eligibility. That gate must not be weakened to admit post-close values.

Instead, add the explicit use class at the manifest/analysis layer. The same authenticated physical record may be:
- `F1_POST_CLOSE_PRE_DRAW` if measured after close but before draw; usable only for forensic analysis;
- `F0_PRE_CLOSE` only if the evidence proves it existed and was available before close;
- `F3_UNKNOWN_TIME` if provenance or timing cannot be established.

Do not silently change the existing validator's meaning, and do not allow a post-close measurement to flow into a forecast PMF or a player-facing recommendation.

## 4. Forensic physical audit — preregistered design

Once authentic records exist, the post-close forensic track may ask whether the physical characteristics of the 28 numbered spheres were associated with draw outcomes. The hypothesis and analysis must be fixed before examining outcomes or before linking physical measurements to outcomes.

### Required per-contest input
- contest ID, draw date, modality, ticket cutoff timestamp, actual extraction timestamp and official timezone;
- machine identity/model/serial/token, final ball-set/case ID and every replacement event;
- 28 unique physical sphere IDs, 1–28 printed-number mapping, each original mass reading and measurement timestamp;
- scale identity, calibration certificate and validity interval, measurement resolution/uncertainty;
- CS-02 inspection, signed weight strip, signatories/roles, machine maintenance and incident record;
- full source bytes, hashes, electronic signatures, custody events and timestamp proof;
- official CS-11, Acta and final result for the same contest.

### Statistical design
1. Define the primary outcome as the set of five drawn printed numbers; verify each number maps to exactly one measured physical sphere for that contest.
2. Keep Clásico and De las Tres separate at ingestion and report both separately before any pooled model.
3. Define the physical mechanism and direction before outcome analysis. Do not choose between heavy/light, extremes, rank, position, machine or set hypotheses after inspecting winners.
4. If a Plackett–Luce or other weighted-without-replacement null is tested, specify the parameter and calibration protocol independently of the outcome set. Do not tune a mass coefficient to the same historical winners and call the fit evidence.
5. Compare to the exact uniform 5-of-28 baseline with correct without-replacement set probabilities. Use randomization/permutation calibration appropriate to the mechanism and control multiplicity across all tested physical covariates.
6. Treat a change of machine, sphere type, set, mapping, calibration or procedure as a predeclared regime variable only when supported by source records. Do not infer a break from a date alone.
7. Require an independent chronological holdout and then a prospective sealed sequence before any claim of operational predictive value.

### Outcomes to report
- Per-number inclusion residuals conditional on recorded physical characteristics.
- Predeclared model log score/log-lift against uniform, with uncertainty and calibration.
- Separate 4/5 and 5/5 performance for any player-facing line strategy; 4/5 must not be hidden by a 5/5-only criterion.
- Number of complete contests, excluded/quarantined contests, missingness by era/modality and provenance pass rate.
- Full multiplicity family, all failed hypotheses and all sensitivity analyses.

## 5. Forecast track — pre-close only

Forecast features can only include information sealed and independently available before ticket cutoff, such as:
- historical outcomes already official before the current cutoff;
- pre-announced draw schedule and modality;
- prior physical measurements only if the current draw's physical sphere identity/mapping is independently proven to be the same and the historical measurement is available before cutoff;
- operating regime metadata published before cutoff, not information recorded only after close.

Do not include current-draw final sphere weights if the procedure measures them after close. Do not claim a player could have used a source just because it is later included in the Acta.

V294 stays frozen and unchanged. New research lines require prospective pre-close seals; retrospective physical findings cannot modify the incumbent or be smuggled into the forecast model.

## 6. Immediate acquisition additions

Add to the V338 request, per contest:
1. automatic sales-close timestamp and signed close sumario;
2. start/end timestamp of the weigh process, every individual reading timestamp and print time;
3. record of the initial sphere set confirmed before close, final set used, any rejected sets, replacement timestamps and reasons;
4. timestamp when the 28-number mapping was locked and any subsequent remapping/replacement;
5. original recording interval and metadata from weigh start through draw end;
6. proof whether any individual weight reading, final set ID or mapping was communicated/published before sales close;
7. record of configuration/version approval and whether it existed before close, without requiring publication of reserved control values.

The request must not ask the agency to create a new historical analysis if no such report exists; request the raw existing source records, reports and logs.

## 7. Decision

- Post-close weighing is a strong source for forensic physical fairness work.
- It is not a valid input to a pre-close betting recommendation under the documented timing sequence.
- Preserve the existing pre-close validator and its quarantine behavior.
- Build a separate forensic-only eligibility/reporting path if and when authenticated post-close records arrive; do not duplicate the existing physical intake validator.
- No physical measurements, signatures or per-contest records have been acquired yet. No bias or predictive edge is claimed.
- Documentation only; no tests or code changes claimed.
- No edits to `main`, canonical history or V294; no merge.