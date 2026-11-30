# V265 official status-only snapshot — 2026-11-28 Chispazo results

**Consulted:** 2026-11-29 08:09:34 America/Mexico_City  
**Scope:** official public status and modality reconciliation only. This is not a primary signed draw record and does not add physical measurements.

## Directly confirmed modality from the official daily mask

Lotería Nacional's official daily PDF for 28-Nov-2026 explicitly labels:
- **Chispazo De las Tres, contest 12401:** 07–09–11–15–25.
- **Chispazo Clásico, contest 12402:** 03–07–09–10–21.

The product page separately maps De las Tres to the **15:00** slot and Clásico to the **21:00** slot. Thus modality is taken from the PDF's explicit headings, not inferred from contest parity or same-day ordering; the time is the published product schedule, not an independently authenticated event timestamp.

Official daily mask PDF:
https://www.loterianacional.gob.mx/Documentos/juegos/Concursosysorteos/Mascarillas/resultados%202026-11-28.pdf?v=28112026221439

Official Chispazo product/schedule page:
https://www.loterianacional.gob.mx/Chispazo/Chispazo

The dedicated Chispazo results page lists contest 12402 and the last 15 contests but does not label the modality in its result table. The mask resolves that public-index ambiguity:
https://www.loterianacional.gob.mx/Chispazo/Resultados

## Evidence classes and custody

| Piece | Classification | What it establishes | Bytes / integrity |
|---|---|---|---|
| SGVO-PRO-05, Rev. 39 | Primary normative document | Current electronic-draw procedure; Normateca lists last update 20-Mar-2026 | Public 38-page PDF link available; raw PDF bytes were not obtained in this run; SHA-256 not calculated |
| Daily mask 28-Nov-2026 | Official published result / modality record, not signed primary Acta | Explicit labels and results for 12401 De las Tres and 12402 Clásico | Public PDF link available; raw bytes were not obtained; SHA-256 not calculated |
| Chispazo product page | Official product/schedule page | Electronic product; published 15:00 and 21:00 slots | HTML page consulted; no version or signed timestamp shown |
| Chispazo results page | Official result index | Lists 12402 and same-day history; no modality field in displayed table | HTML page consulted; not an Acta |
| Chispazo regulation PDF | Primary normative document | Lotería's legal framework lists the 2003 regulation, last reformed 07-Mar-2012; Article 8 distinguishes the Acta as official result and website/mask as informational | Public PDF link available; raw bytes not obtained; SHA-256 not calculated |
| 17-Nov-2026 livestream notice | Official communication image | Says electronic draws are streamed exclusively on Facebook; the later 28-Nov mask itself lists the website, Facebook, Twitter and YouTube | Public JPG link available; raw bytes not obtained; no draw-specific recording retrieved |
| SEGOB 2026 Traditional Draws Regulation | Primary normative document for a different modality | Applies to traditional draws; excluded from Chispazo electronic evidence | SIDOF public record; not used to infer Chispazo procedure |

The Chispazo regulation is listed by Lotería Nacional's current legal-framework page as the 2003 regulation with last reform on 7-Mar-2012. It says the legally official winning result is what is recorded in the Article 15 Acta, while website and result-mask publications are informational. Article 15 requires an Acta recording antecedents, results and incidents, signed by the SEGOB Inspector and the participating officials. This is why the daily mask is not promoted to primary signed evidence.

## Temporal boundary and predictive eligibility

SGVO-PRO-05 Rev. 39 remains the governing public procedure for electronic draws. Its policy 9 sets automatic sales close at 15:00 for De las Tres and 21:00 for night draws; the procedure then places weighing after the close. The official product page maps the Clásico slot to 21:00. The mask's publication date is not the sales-close timestamp.

For contest 12402, no SICAL close receipt, CS-02, initial planned-set confirmation, Tira de Pesaje, final-set substitution record, CS-11, signed Acta, machine/ball RFID log, maintenance/calibration record, incident log, original room video, signed participation/cancellation files, MJF, trusted timestamp or custody ledger was obtained. Consequently, no contest-specific physical variable can be joined to 12402 and no V265 physical evaluation is justified.

## V265 contract review

The V265.1 evaluator on the PR branch:
- requires an explicit Classic slot and timezone-aware declared pre-close timestamps;
- separates `planned_sphere_set_id_preclose` from `final_sphere_set_id_postweigh`;
- uses only the planned set ID and machine ID as model features; final set is audit-only;
- checks that a supplied source URL is HTTP(S) and a supplied SHA-256 is syntactically 64 hex characters, but does not fetch or hash the cited source bytes;
- does not ingest per-sphere weights, RFID tag-to-number mapping/read timestamps, extraction order/per-ball timestamps, maintenance/calibration histories or incident details;
- hardcodes `actionable_for_betting=false`; it does not ingest/verify the project's anytime e-value or independent custody.

The new mask PDF contributes no physical covariates. V265 remains an association-screening research evaluator, not a physical-bias test.

## Livestream clarification

Lotería Nacional's 17-Nov-2026 communication image says electronic-draw transmissions will be exclusively on Facebook. However, the later 28-Nov daily mask footer says to follow live transmissions through the official website and lists Facebook, Twitter and YouTube. These are conflicting official channel statements; the later mask prevents treating the Facebook-only notice as an unambiguous current rule. Neither a channel notice nor a public livestream establishes possession of the original continuous recording required by SGVO-PRO-05 policy 30.

17-Nov communication image:
https://www.loterianacional.gob.mx/Documentos/Boletin/17112026101841.jpg

28-Nov mask footer (lines 158–164 in the web-rendered PDF) lists the website, Facebook, Twitter and YouTube.

## Acquisition result and blockers

Binary retrieval of the official SGVO-PRO-05 and 28-Nov mask PDFs failed in the execution environment (DNS/network retrieval failure). The web-rendered official document text was inspected, but **no original PDF bytes were retained and no source SHA-256 is claimed**. The repository stores only this status transcription and its structured JSON; it does not mirror the source PDFs.

No access-to-information request was submitted. Lotería Nacional's official information-request route is:
https://www.loterianacional.gob.mx/Transparencia/SolicitudesAccesoInformacion

Production remains **BLOCKED / RESEARCH_ONLY_NO_EDGE**. This update is evidence of public result publication and modality labeling only. It is not evidence of a physical mechanism or predictive advantage. OOS, multiplicity and anytime e-value gates remain unsatisfied.
