# Official Chispazo status refresh — 28-Nov-2026 13:54 CDMX

Status-only observation. No result is inferred, no physical evidence is claimed, and no canonical history is appended.

## Official result page

At observation time, the dedicated Chispazo results page still displayed:

- Latest published contest: **12400**
- Date: **27-Nov-2026**
- Winning combination: **03 12 15 17 18**
- Next draw date: **28-Nov-2026**
- No winning combination for 28-Nov was displayed.

Source: https://www.loterianacional.gob.mx/Chispazo/Resultados

## Two distinct 28-Nov Chispazo slots

A fresh search-index snapshot of the official commercializer home page displayed **Chispazo / “Ilumina tu suerte”**, 28-Nov-2026 at **15:00**, contest **12401**. However, a direct HTML open of that same page is stale and still shows 27-Nov-2026 at 15:00, contest **12399**. Therefore 12401 is recorded as a fresh official indexed listing, but its direct-page corroboration is pending. The official Chispazo product page identifies 15:00 as **De las Tres**.

The current official Lotería Nacional home page directly displayed 28-Nov-2026 at **21:00**, contest **12402**. The official Chispazo product page identifies 21:00 as **Clásico**.

Sources:

- https://comercializadores.loterianacional.gob.mx/home/ (fresh search-index listing; direct HTML cache is stale)
- https://comercializadores.loterianacional.gob.mx/Home/Index (direct HTML snapshot still shows the prior-day 12399 listing)
- https://www.loterianacional.gob.mx/ (current direct listing of 12402 at 21:00)
- https://www.loterianacional.gob.mx/Chispazo/Chispazo

This corrects the earlier status overlay's `classic_2100_contest_id: null`: the 21:00 contest is now explicitly listed as **12402**. It does not supply a result.

## Mask and physical evidence boundary

The visible first-page entries of the official mask index listed traditional products dated through 27-Nov-2026; no 28-Nov Chispazo mask was visible in those entries:

https://www.loterianacional.gob.mx/Mascarillas/ListasPremios

No original 28-Nov Chispazo mask PDF bytes, signed Acta, CS-11, weighing strip, CS-02, calibration certificate, signed participation file, original video, RFC 3161 token, external ledger proof, independent custody record, or two sealed pre-close outputs were acquired in this observation. Original source bytes were not captured; source-byte SHA-256 remains **NOT_CAPTURED**.

## Artifact

- Status overlay: `data/official-overlays/2026-11-28_1354_official_pre_draw_status_only.json`
- Observation timestamp: `2026-11-28T13:54:32-06:00`
- Timezone: `America/Mexico_City`

## Guardrails

- No canonical history append.
- V294 remains frozen.
- No write to `main`, merge, or promotion.
- Production remains `BLOCKED / RESEARCH_ONLY_NO_EDGE`.

### Source freshness qualification

The 15:00 contest ID 12401 comes from the current search-index snapshot of the official commercializer page, not its stale direct HTML representation. The direct page still shows the previous day's 12399. Do not treat this as a fully corroborated direct-page observation until the official page refreshes. The 21:00 contest 12402 is directly visible on the official Lotería Nacional home page. The 15:00/21:00 modality mapping is independently explicit on the official Chispazo product page.
