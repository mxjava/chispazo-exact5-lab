# V327 — Four-day explicitly labelled Chispazo Clásico mask series

**Observation date:** 2026-12-30  
**Status:** FOUR CONSECUTIVE DAILY MASKS LOCATED; MODALITY EXPLICITLY LABELLED  
**Scope:** Chispazo Clásico contests 12458, 12460, 12462, 12464  
**Classification:** DESCRIPTIVE SOURCE RECONCILIATION ONLY — NO PREDICTIVE CLAIM

## 1. Purpose

Extend V326 with a short, auditable run of official Lotería Nacional daily result-mask PDFs. Each PDF visually labels the De las Tres and Clásico panels and reports prize-tier winner counts, individual payouts and total distribution.

The PDFs are public result publications, not the Article 15 official acts. They support discovery and descriptive reconciliation; they do not replace the official-act authority required by the regulatory evidence contract.

## 2. Explicitly labelled Classic observations

All four rows below are read from the **Chispazo Clásico** panel in the corresponding first-party daily PDF. Values are transcribed as printed.

| Date | Classic contest | Winning numbers | 5-hit winners | 4-hit winners | 3-hit winners | 2-hit winners | Total winners | Total distributed |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| 2026-12-26 | 12458 | 21 22 23 26 28 | 7 | 403 | 5,869 | 42,583 | 48,862 | $1,336,852.54 |
| 2026-12-27 | 12460 | 03 13 17 19 28 | 1 | 317 | 7,364 | 49,090 | 56,772 | $1,442,238.83 |
| 2026-12-28 | 12462 | 09 12 15 18 24 | 3 | 484 | 8,470 | 51,508 | 60,465 | $1,515,221.82 |
| 2026-12-29 | 12464 | 05 11 17 19 20 | 3 | 291 | 6,773 | 46,973 | 54,040 | $1,412,335.59 |

Source PDFs (first-party):
- 2026-12-26: https://loterianacional.gob.mx/Documentos/juegos/Concursosysorteos/Mascarillas/resultados%202026-12-26.pdf?v=26122026222524
- 2026-12-27: https://www.loterianacional.gob.mx/Documentos/juegos/Concursosysorteos/Mascarillas/resultados%202026-12-27.pdf?v=27122026221746
- 2026-12-28: https://loterianacional.gob.mx/Documentos/juegos/Concursosysorteos/Mascarillas/resultados%202026-12-28.pdf?v=28122026220537
- 2026-12-29: https://loterianacional.gob.mx/Documentos/juegos/Concursosysorteos/Mascarillas/resultados%202026-12-29.pdf?v=29122026221617

The 2026-12-28 and 2026-12-29 PDFs were visually inspected: each has separate panels explicitly titled “Chispazo De las tres” and “Chispazo Clásico.” The 2026-12-27 PDF text extraction separately labels contest 12460 “Chispazo Clásico.” The 2026-12-26 PDF text and visual panel label contest 12458 “Clásico.”

## 3. Arithmetic checks

Across these four reported Classic contests:
- Total reported prize-tier winners: 220,139.
- Sum of reported total distributions: $5,706,648.78.
- Reported 5-hit winners: 14.
- Reported 4-hit winners: 1,495.
- Reported 3-hit winners: 28,476.
- Reported 2-hit winners: 190,154.

These are arithmetic aggregates of four published daily masks, **not** counts of unique people, paid simple lines, tickets sold, or independent observations of player preferences. The same person may appear in multiple contests; multiple-play tickets and operational winner definitions may affect the unit counted.

## 4. Interpretation boundary

This short run shows that aggregate prize-tier counts are consistently published in the daily masks and that the modality can be explicitly identified from the visual panels. It does not identify:
- total paid entries or sales denominators;
- number of distinct combinations sold or duplicate frequency;
- number-level or combination-level selection popularity;
- the number of unique players;
- whether the distribution of winners is unusual under a correctly specified ticket-sales model.

Do not divide winner counts by an assumed sales volume, infer popularity from the winning combination, or fit a predictive model to these four observations.

## 5. Data quality and authority

The daily PDFs themselves state that if published results differ from official results, the official results prevail. Preserve that caveat. No original PDF bytes, HTTP headers, byte lengths or SHA-256 hashes have been acquired in this workstream; URLs and extracted/visually inspected content are recorded as source locators, not as byte-level custody evidence.

The Article 15 act, signer/authority evidence and any corrections remain required for authenticated outcomes under the existing DR-17B hierarchy. This document does not claim those records were obtained.

## 6. Next acquisition gate

To test a ticket-popularity or shared-prize hypothesis, request from Lotería Nacional, by contest and modality:
1. Total paid sales and paid entry/line counts.
2. A data dictionary defining “winner” and whether the count is per ticket, per simple line, per claim or another unit.
3. Treatment of 6- and 7-number multiple combinations in sales and winner counts.
4. Number of distinct combinations and duplicate frequency, or a privacy-preserving aggregate equivalent.
5. Any available anonymized ticket-selection aggregates, with a documented aggregation method.
6. Article 15 acts and correction records for outcome authentication.

If ticket-level/aggregate selection data and a denominator are unavailable, keep this as descriptive prize reporting and do not claim a popularity signal.

## 7. Decision and non-interference

**V327 decision: FOUR-DAY EXPLICIT CLASSIC PRIZE-COUNT SERIES RECONSTRUCTED FROM PUBLIC MASKS; NO POPULARITY IDENTIFICATION; NO EDGE EVIDENCE.**

Documentation-only research branch. No code tests claimed. No canonical history, V294, main, prior reports or PR #240 modified. No official information request was submitted. No model was retuned and no forecast was generated from this series.
