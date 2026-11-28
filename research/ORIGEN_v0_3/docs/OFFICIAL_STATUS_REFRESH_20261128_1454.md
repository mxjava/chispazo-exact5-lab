# Official Chispazo status refresh — 2026-11-28 14:54 CDMX

**Classification:** status-only pre-draw observation. No result is asserted for either 28-Nov Chispazo draw.

## Direct official observations

- The dedicated [Chispazo results page](https://www.loterianacional.gob.mx/Chispazo/Resultados) still displayed contest **12400**, dated 27-Nov-2026, combination **03 12 15 17 18**, and only stated that the next draw date is 28-Nov-2026. It did not show a 28-Nov winning combination.
- The official [Chispazo product schedule](https://www.loterianacional.gob.mx/Chispazo/Chispazo) explicitly maps **De las Tres to 15:00** and **Clásico to 21:00**.
- The official [Lotería Nacional home index](https://www.loterianacional.gob.mx/home/index) and [commercializer home index](https://comercializadores.loterianacional.gob.mx/home/index) directly display **28-Nov-2026, 21:00, contest 12402** under the Chispazo card “Ilumina tu suerte”. This is the Clásico slot.
- The commercializer page also has a separate 15:00 card labelled “Siempre hay un ganador” with contest 37009. That card is not Chispazo and must not be confused with De las Tres.
- The official [mask index](https://www.loterianacional.gob.mx/Mascarillas/ListasPremios) still displayed 27-Nov-2026 as its latest visible date; no 28-Nov Chispazo mask was visible.
- A prior search-index snippet suggested contest 12401 at 15:00, but the opened direct commercializer HTML did not corroborate that Chispazo contest ID. It is excluded from the target register. For De las Tres, only the 15:00 modality/time is confirmed here; no contest ID or result is asserted.

## Evidence boundary

These pages establish public schedule/publication status only. They do not establish the physical draw record. No original 28-Nov mask/PDF bytes, signed Acta, CS-11, weighing strip, CS-02, calibration certificate, signed participation/cancellation file, original video, RFC 3161 token, external ledger proof, independent custody record, or two sealed pre-close outputs were acquired. Original source-byte SHA-256 remains **NOT_CAPTURED**.

## Guardrails

**Process incident:** an automation call accidentally created this document on `main` in commit `96a7d14d9634efd57d39a61eaa5b3cad67c51573`. The file was then deleted from `main` in cleanup commit `c6305041b1c5b32fe0a6aaf9af1ab6e719e81378`; a direct `fetch_file` check returned 404 afterward. The main branch history therefore contains both commits, so the no-main-write guardrail was breached even though the file is absent from the current main tree. The canonical historical CSV blob remains unchanged. No V294 change, merge/promotion, canonical append or model retuning occurred. Production remains **BLOCKED / RESEARCH_ONLY_NO_EDGE**.
