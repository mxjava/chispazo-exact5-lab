# Official Chispazo status refresh — 28-Nov-2026 17:56 CDMX

**Classification:** status-only. This update records the published 15:00 result and the still-pending 21:00 Classic schedule. It does not authenticate the physical draw and does not append canonical history.

## 15:00 draw — contest 12401

The dedicated official Chispazo results page now directly displays:

- Contest: **12401**
- Date: **28-Nov-2026**
- Combination: **07 09 11 15 25**
- 5-number winners: 3
- Next draw date: 28-Nov-2026

Direct source: https://www.loterianacional.gob.mx/Chispazo/Resultados

The results page does not itself print the draw time or modality. The official Chispazo product page maps **15:00 to De las Tres** and **21:00 to Clásico**:

https://www.loterianacional.gob.mx/Chispazo/Chispazo

Accordingly, contest 12401 is classified as **schedule-inferred De las Tres**, not mask-confirmed. The official commercializer result page also displays 12401 with the same combination:

https://comercializadores.loterianacional.gob.mx/Chispazo/Resultados

This direct-page update resolves the earlier stale-page caveat for the 12401 result listing. It does not convert the result page into primary physical evidence.

## 21:00 draw — contest 12402

The official Lotería Nacional home index lists **28-Nov-2026, 21:00, Chispazo contest 12402**. The product page maps 21:00 to **Clásico**.

Source: https://www.loterianacional.gob.mx/home/index

At the observation time, 17:56 CDMX, the 21:00 result was not yet published. No winning combination is asserted for 12402.

## Mask and physical-evidence boundary

The visible first-page view of the official mask index currently shows traditional-product entries through 27-Nov; no 28-Nov Chispazo mask is exposed in that captured view:

https://www.loterianacional.gob.mx/Mascarillas/ListasPremios

No original 28-Nov Chispazo mask PDF bytes, signed Acta, CS-11, weighing strip, individual measurements, CS-02, calibration certificate, signed participation/cancellation file, original video, RFC 3161 token, external ledger proof, independent custody record, or two pre-close output seals were acquired. Original PDF bytes were not captured, so source-byte SHA-256 remains NOT_CAPTURED.

The previously reviewed public SGVO-PRO-05 revision 39 remains a procedural source. It is not an independently provisioned trust anchor and no new revision was identified in this refresh:

https://loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf

## Artifact

- Machine-readable status overlay: data/official-overlays/2026-11-28_1756_official_result_status_only.json
- Observation timestamp: 2026-11-28T17:56:50-06:00
- Timezone: America/Mexico_City

## Guardrails

- No canonical history append.
- V294 remains frozen.
- No write to main, merge, or promotion.
- Production remains BLOCKED / RESEARCH_ONLY_NO_EDGE.
