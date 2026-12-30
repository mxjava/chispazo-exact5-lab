# V330 — SICAL 2024–2026 continuity, six-year migration and successor-system gate

**Observation date:** 2026-12-30  
**Status:** 2024 TECHNICAL SPECIFICATION CONFIRMS DATA REQUIREMENTS; CONTRACT PERIOD ENDED 2026-09-30; SUCCESSOR NOT YET IDENTIFIED  
**Classification:** PRIMARY PROCUREMENT DOCUMENT EVIDENCE — OPERATIONAL FILES NOT ACQUIRED

## 1. Stronger and more recent first-party evidence

The later Lotería Nacional SICAL procurement, LA-06-HJY-006HJY001-T-259-2024, repeats and strengthens the 2021 technical evidence.

The 2024 specification states:
- Daily sales/cancellation files by product and modality, including **Chispazo de las Tres** and **Chispazo Clásico**.
- File header/detail/totals sections, ASCII comma-separated format, with header fields describing file/product name, creation date, type/content, columns and schema version.
- Daily Internet files for winning masks, winner tickets and centinela controls. The tickets file is explicitly described as containing only winners and their prize/draw details; centinela is the total number of records in that winner-ticket file.
- Draw-level interfaces display gross sales, cancellations and net sales for each contest/draw.
- The system supports six-year historical data migration, with the specification explicitly naming sales, winners, incidents, terminal information and paid prizes among the historical fields to be migrated.
- The Chispazo section confirms 15:00 De las Tres and 21:00 Clásico, both daily.

Primary sources:
1. 2024 SICAL technical specification:
   https://www.loterianacional.gob.mx/Documentos/Legal/AdqLic/LA-06-HJY-006HJY001-T-259-2024.PDF
   - PDF page 41–42: sales/interface modules and generated sales files.
   - PDF page 90: Chispazo modalities and daily draw schedule.
   - PDF page 143: gross sales, cancellations and net sales per contest.
   - PDF page 144: daily sales/cancellation files by product/modality and winner/centinela files.
   - PDF page 34: six-year historical migration requirement.
2. DOF award notice:
   https://dof.gob.mx/nota_detalle_popup.php?codigo=5741908
   - Award dated 16 October 2024 to IGT México Lottery and IGT Global Solutions Corporation.
   - Awarded service period shown as 2024–2026.
3. Public social witness report:
   https://loterianacional.gob.mx/Documentos/Legal/AdqLic/TESTIMONIO%20P%C3%9ABLICO%20TESTIGO%20SOCIAL%20SICAL%202024-2026.PDF
   - Describes the procurement/contract period as 1 October 2024 to 30 September 2026.

## 2. Temporal discontinuity that must be resolved

As of this observation date, 2026-12-30, the identified SICAL 2024–2026 contract period ended on 2026-09-30. The 2024 procurement specification is strong evidence of the required design and historical migration obligations during that contract, but it is **not** evidence that the same provider, system, files or access interfaces remain operational after 2026-09-30.

No successor SICAL award, extension, bridge contract, transition record, or post-September-2026 system custodian has yet been verified in this research.

Therefore, the acquisition request must ask Lotería Nacional to identify:
- the contract/operator/system in force from 2026-10-01 onward;
- the data custodian and current administrative/technical area;
- whether the six-year migration was completed, its acceptance record and the receiving repository;
- whether historic sales, winners and incident data for Chispazo were migrated intact;
- whether any schema, product codes or file formats changed during transition.

Do not assume IGT still operates the system after the stated contract end date.

## 3. What the six-year migration requirement changes

The 2024 specification explicitly requires migration of at least six years of historical information and identifies sales and winner data among the possible fields. That makes the 2019–2026 request range especially well-grounded, but the procurement clause alone does not prove migration was completed or that every transaction field was retained for six years.

The request should seek:
1. the migration plan and scope;
2. the source and destination system names;
3. the migration completion/acceptance report;
4. exception/reconciliation reports and rejected-record counts;
5. field-level coverage and retention periods for sales, cancellations, winners and transaction detail;
6. current availability of per-contest historical exports.

## 4. Refined request addendum — not submitted

Add the following to the V329 draft:

> Además, solicito informar si se ejecutó la migración de información histórica prevista en la convocatoria LA-06-HJY-006HJY001-T-259-2024, cuyo Anexo Técnico establece migrar al menos seis años de información y menciona, entre otros campos, ventas, ganadores, incidencias, información de terminales y premios pagados. Solicito copia de los documentos existentes que acrediten alcance, fecha de ejecución, sistema de origen, sistema receptor, aceptación, conciliación, excepciones y registros rechazados, así como la identificación del área que actualmente resguarda los datos.
>
> Debido a que el periodo contractual SICAL 2024–2026 publicado para el procedimiento LA-06-HJY-006HJY001-T-259-2024 concluyó el 30 de septiembre de 2026, solicito identificar el contrato, proveedor, plataforma y área responsable que hayan asumido la operación a partir del 1 de octubre de 2026, así como los documentos de transición, continuidad o migración correspondientes. Si no hubo sustitución o extensión, solicito indicarlo expresamente.
>
> Solicito que la búsqueda comprenda tanto los archivos diarios de ventas y cancelaciones por producto/modalidad como los reportes por concurso/sorteo con ventas brutas, cancelaciones y ventas netas, para Chispazo Clásico y Chispazo De las Tres. Solicito que se informe por separado qué campos históricos se conservaron y cuáles dejaron de estar disponibles, con su fundamento documental.

## 5. Research decision

**V330 decision: THE EXISTENCE OF A SPECIFIED SIX-YEAR MIGRATION AND DRAW-LEVEL SALES DATA MODEL IS DOCUMENTED; ACTUAL MIGRATION, RETENTION, POST-2026 CUSTODY AND ACCESS ARE UNVERIFIED.**

This strengthens the case for requesting the historical records, but does not supply any actual sales denominator or selected-number dataset. It does not create predictive evidence or justify model changes.

A winner-only file cannot reveal the full distribution of player selections. Even if the historical sales counts are acquired, they support exposure/denominator analysis, not a number-popularity model, unless anonymized selection data or a valid alternative is also provided.

## 6. Non-interference

Documentation-only branch. No changes to main, canonical history, V294, or PR #240. No raw operational data acquired. No request submitted. No model was trained or retuned. No tests claimed.
