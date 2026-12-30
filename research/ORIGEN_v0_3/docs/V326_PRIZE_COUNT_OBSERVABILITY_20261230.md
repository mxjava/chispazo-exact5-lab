# V326 — Chispazo prize-count observability and popularity-data gate

**Observation date:** 2026-12-30  
**Status:** PUBLIC AGGREGATE PRIZE COUNTS CONFIRMED; TICKET-LEVEL SELECTION DATA NOT OBSERVED  
**Scope:** Chispazo; Classic modality must be explicitly sourced per contest  
**Classification:** RESEARCH ONLY — NOT A PREDICTIVE MODEL

## 1. Finding

Lotería Nacional's public results surfaces expose more than winning numbers. They can expose, by prize tier, the number of winning entries, individual payout and total amount distributed. The official daily result-mask PDF also labels the two modalities separately.

This creates an auditable source for **aggregate prize-tier outcomes**. It does not expose the full set of purchased combinations, the number of distinct lines sold, sales denominators, or the selection frequency of each number/combination. Therefore winner counts must not be described as ticket-popularity measurements.

## 2. First-party observations captured during discovery

### Explicitly labelled Classic — contest 12460

Official daily result-mask PDF for 2026-12-27 labels contest 12460 as “Chispazo Clásico” and reports:

| Tier | Hits | Winning entries | Individual payout |
|---|---:|---:|---:|
| 1 | 5 | 1 | $319,175.57 |
| 2 | 4 | 317 | $949.54 |
| 3 | 3 | 7,364 | $44.97 |
| 4 | 2 | 49,090 | $10.00 |
| **Total** | — | **56,772** | **$1,442,238.83 total distributed** |

Winning set: 03, 13, 17, 19, 28.

Source: https://www.loterianacional.gob.mx/Documentos/juegos/Concursosysorteos/Mascarillas/resultados%202026-12-27.pdf?v=27122026221746

The PDF is a public result mask, not the Article 15 official act. It is suitable for discovery and reconciliation only unless the governing authority hierarchy is independently satisfied.

### Official results page — contest 12464

The official results page currently reports contest 12464, dated 2026-12-29:

| Tier | Hits | Winning entries | Individual payout |
|---|---:|---:|---:|
| 1 | 5 | 3 | $105,421.31 |
| 2 | 4 | 291 | $1,024.94 |
| 3 | 3 | 6,773 | $48.44 |
| 4 | 2 | 46,973 | $10.00 |
| **Total** | — | **54,040** | **$1,412,335.59 total distributed** |

Winning set: 05, 11, 17, 19, 20.

Source: https://www.loterianacional.gob.mx/Chispazo/Resultados

**Modality field:** UNRESOLVED in this capture. Do not assign Classic solely from contest parity, ordering, or an inferred schedule. Obtain an explicitly labelled daily mask or official act before using this row in a Classic-only series.

These two observations establish field availability only. They are not a statistical sample and support no inferential or predictive claim.

## 3. What these counts do and do not measure

Observed:
- Winning-entry counts conditional on the realized winning set, by prize tier.
- Individual payouts and aggregate distributed amounts, where published.
- In explicitly labelled daily masks, the draw modality and contest identifier.

Not observed:
- All tickets or simple combinations sold.
- Number of distinct combinations sold, duplicate-line frequency or sales denominator.
- Full ticket-level selections or number-level popularity.
- Whether a reported “winner” corresponds to one simple line, a multiple entry, a shared/aggregated claim, or another operational unit unless Lotería Nacional defines it.
- The Article 9 pre-draw participation file or its signed manifest.

Consequently, prize-tier winner counts are **outcome-conditioned aggregate counts**, not a direct measure of player preference. The 2-hit tier is especially unsuitable as a popularity proxy without the exact operational definition, ticket-volume denominator and treatment of multiple entries.

## 4. Data acquisition protocol

For every candidate contest, preserve:
1. Original official daily PDF bytes, exact URL, HTTP response metadata, byte length and SHA-256.
2. Official result-page capture with retrieval timestamp and exact contest identifier.
3. Explicit modality label from the source; otherwise set modality to UNKNOWN and exclude from modality-specific analysis.
4. Winning numbers, tier hit counts, individual payouts and total distributed amount exactly as published.
5. Any corrections/replacements and the later source that supersedes the earlier capture.
6. Where available, the Article 15 act and authority/signature metadata, kept distinct from public web publication.
7. A row-level provenance manifest linking every parsed field to a page/table/line in the captured source.

Never silently fill missing fields, infer modality from odd/even contest numbers, or reconstruct original bytes from rendered text.

## 5. Research gate before any popularity or shared-prize hypothesis

A valid ticket-popularity study requires, at minimum, a written institutional definition and access to:
- Total sales or number of paid entries per contest and modality.
- Entry/line counts, including the treatment of 6- and 7-number multiple plays.
- Number of distinct combinations and duplicate frequency, or a privacy-preserving aggregate equivalent.
- Prize-tier winner-count definitions and their relationship to paid lines.
- A stable contest/modality identifier and a correction history.

If those data are unavailable, restrict work to descriptive prize-tier reporting. Do not infer the public's number preferences from winning combinations or winner counts.

A prospective study must pre-register its unit of analysis, outcome, null, scoring rule, stopping rule and multiplicity correction before collecting the evaluation window. Any claimed advantage must be evaluated on untouched future contests, separately for Classic and De las Tres, with 4/5 and 5/5 reported separately. No subgroup selection or retuning on the evaluation period.

## 6. Decision

**V326 decision: DATA-SOURCE DISCOVERY SUCCESS; POPULARITY HYPOTHESIS NOT IDENTIFIABLE FROM CURRENT PUBLIC FIELDS.**

The newly confirmed prize-tier counts improve auditability of public outcomes and prize concentration. They do not create a predictive signal, do not repair the missing official-act evidence, and do not justify changing V294 or any frozen model.

## 7. Non-interference

Documentation-only research branch. No changes to `main`, canonical history, V294, prior experiment reports, or PR #240. No official request was submitted. No data was fabricated or inferred from unavailable ticket-level records.
