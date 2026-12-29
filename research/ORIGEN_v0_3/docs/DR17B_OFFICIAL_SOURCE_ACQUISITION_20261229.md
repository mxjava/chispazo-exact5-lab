# DR-17B — Official source acquisition finding and request plan

**Observation date:** 2026-12-29  
**Classification:** RESEARCH / PUBLIC SOURCE LOCATED / PRIMARY BYTES NOT CAPTURED / NO AUTHENTICATED OUTCOME  
**Scope:** Chispazo Classic and its interleaved De las Tres sequence

## 1. First-party source located

The Lotería Nacional official Números Ganadores index exposes a link labelled **Histórico Chispazo**. Its exact target is:

`https://loterianacional.gob.mx/Documentos/Historicos/Chispazo.csv`

The link is on the official index:
`https://loterianacional.gob.mx/DatosAbiertos/NumerosGanadores`

The index's HTML link is first-party evidence that Lotería Nacional publishes or intends to publish this historical file. During this acquisition attempt, the official endpoint could not be retrieved by the available web reader (CSV content-type inaccessible) or container download client. No response body, headers, byte length, SHA-256, schema or modality field has therefore been captured. Do not infer a successful download.

The official product page confirms two daily modalities: De las Tres at 15:00 and Clásico at 21:00. The official FAQ describes historical results availability and the update schedule, but neither establishes the official-act status of a row.

## 2. Authority hierarchy

The official Chispazo regulation (last reform shown as 7 March 2012) states in Article 8 that official winning results are those recorded in the Article 15 act; terminal, telephone, website and result-mask publications are informational and the act prevails if there is a discrepancy. Article 15 requires the act to record the draw background, results and incidents and to be prepared with and signed by the designated SEGOB inspector and specified Lotería Nacional officials.

Article 9 additionally describes the pre-draw participation-file electronic signature and delivery to the inspector before the ceremony. This is separate evidence from the post-draw act.

Thus:
- Historical CSV and daily masks are useful for discovery and reconciliation, not by themselves the official outcome authority.
- The official act (or a documented, legally/operationally authorized substitute) and its signer/authority evidence are required for an authenticated outcome claim.
- A CSV row may be used as an auxiliary locator only after exact bytes and schema are obtained and independently reconciled; it must not silently define a Classic-only ordinal.

## 3. Records to request from Lotería Nacional

For a bounded date/contest range and specifically the Classic modality, request electronic copies in original native format where retained, or certified copies where electronic originals are unavailable:

1. The exact original response bytes of the official `Chispazo.csv` historical file, with its current schema/data dictionary, publication date, revision history, field definitions and explanation of how each row identifies contest number, date, modality and five winning numbers.
2. The complete Article 15 act for each requested Chispazo Classic contest, including all pages, annexes, signatures, signer names/roles, inspector designation/commission, and any correction, replacement or incident record.
3. Any official act index/register that maps contest number, date, modality and act folio.
4. For each act, the original electronic signature or signed electronic file, validation certificate/chain, signature metadata and any available trusted timestamp / custody record.
5. If an act was delayed under Article 15 bis or another exception, the supporting record and delivery date.
6. For modality reconciliation, official daily records identifying both De las Tres and Classic contest IDs for the same date; do not infer modality only from clock time.
7. For the pre-draw evidence track (separate from outcome authentication): Article 9 participation-file signature manifest, inspector receipt, storage deposit/access log, and any records showing the electronic signature was made before the ceremony.
8. A statement identifying the responsible administrative area and archive series holding these records, and whether any requested records are unavailable, transferred, destroyed under an authorized retention schedule, or reserved/confidential, with the corresponding legal basis.

Prefer delivery through the Plataforma Nacional de Transparencia in original electronic files. Ask that documents not be recreated in spreadsheets or reserialized; request native bytes and associated metadata.

## 4. Official contact / request channel located

Lotería Nacional's official Solicitudes de Acceso a la Información page:
`https://www.loterianacional.gob.mx/Transparencia/SolicitudesAccesoInformacion`

The official Unidad de Transparencia page lists:
- Email: `unidad.transparencia@loterianacional.gob.mx`
- Phone: `55 5482 0000`, extensions 4920 and 4925
- Address: Avenida Insurgentes Sur 1397, Piso 11, Col. Insurgentes Mixcoac, Benito Juárez, CP 03920, Ciudad de México.

Submission through the Plataforma Nacional de Transparencia is the preferred route because it provides a folio and tracking record. No request has been submitted by this research process.

## 5. Capture protocol once supplied

On receipt:
1. Preserve exact downloaded/received bytes and original filenames; retain email/portal envelope and metadata.
2. Record acquisition operator, channel, UTC/local receipt time, HTTP or portal headers where available, byte length and SHA-256.
3. Independently verify digital signatures and certificate chains; do not treat a PDF image of a signature as a cryptographic signature.
4. Parse the CSV without rewriting it; record encoding, delimiter, header, line endings, row count, duplicate contest IDs and missing fields.
5. Establish modality only from an explicit authoritative field or act-level cross-reference. Reconcile all rows against official masks and acts, recording conflicts rather than overwriting.
6. Build a derived Classic-only index preserving original contest IDs, source row offsets, act folios and source digests.
7. Have a second reviewer independently reproduce the derivation and digest.

Until these steps pass, statuses remain `SOURCE_LOCATED_BYTES_UNAVAILABLE` and `OFFICIAL_OUTCOME_AUTHENTICATION_INCOMPLETE`. No canonical history, V294, model score or evidence eligibility is changed.

## 6. Public first-party references

- Números Ganadores index: `https://loterianacional.gob.mx/DatosAbiertos/NumerosGanadores`
- Official CSV target: `https://loterianacional.gob.mx/Documentos/Historicos/Chispazo.csv`
- Chispazo product and schedule: `https://www.loterianacional.gob.mx/Chispazo/Chispazo`
- Chispazo results publication: `https://www.loterianacional.gob.mx/Chispazo/Resultados`
- Chispazo regulation: `https://loterianacional.gob.mx/Documentos/Legal/ReglamentoJuegos/Reglamento-Chispazo.pdf`
- Transparency request channel: `https://www.loterianacional.gob.mx/Transparencia/SolicitudesAccesoInformacion`
- Transparency Unit contact: `https://www.loterianacional.gob.mx/Transparencia/UnidadTransparencia`
