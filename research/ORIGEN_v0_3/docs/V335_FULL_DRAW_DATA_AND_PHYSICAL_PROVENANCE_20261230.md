# V335 — Full Draw Data and Physical Provenance Acquisition (2026-12-30)

## Executive decision

Combine two official record chains into one draw-level evidence package:

1. **Purchased participations:** the Chispazo regulation (Article 9) describes a complete per-draw participation file generated after sales close, electronically signed and deposited under OIC custody. The official SGVO-PRO-05 process describes SICAL participation and cancellation files, integrity signatures, upload into Lotería's "Selección de Ganadores" database, reconciliation of gross/cancelled/net sales, re-generation when files are damaged or totals differ, and deposit of signed CD/DVD media and the MJF in a safe.
2. **Physical draw:** SGVO-PRO-05 describes equipment inspection CS-02, weighing of balls, signed weight strips attached to draw records, and control of the numbers entered on CS-11. Lotería's 2018–2024 management report describes 14 electronic draw machines delivered in March 2022, RFID on machines and balls, and 10 ball sets per named product, including Chispazo.

This creates a tractable path to a single row per contest with:
- complete purchased selections and cancellation/replacement history;
- original file signatures and custody trail;
- sales-close / Selection-of-Winners reconciliation;
- machine ID, ball-set ID, RFID IDs and per-ball weights;
- equipment inspection, maintenance and calibration records;
- official result, acta, CS-11 and winning reports.

This is a data-acquisition strategy, **not evidence that a physical bias exists**. No participation file, signed source file, physical measurement or complete per-draw provenance record has yet been acquired.

## Source 1 — SGVO-PRO-05 "Sorteos", official current normative directory

Public official PDF:
https://www.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf

The correct current Normateca entry is the **electronic-draw procedure SGVO-PRO-05, revision 39, DN-07 version 09**, with last update/publication 20-Mar-2026. The authoritative URL is `sgvo_pro_05.pdf`, not the distinct older `svo_p_05.pdf` file. The current Normateca index lists “Procedimiento Sorteos Electrónicos” with that last-update date. The revision history in the correct PDF records revision 38 in July 2024 and revision 39 in March 2026; revision 39 aligns the procedure with the authorized operating structure after the 2-Jan-2026 Organic Statute change. There is no missing revision-history entry in the correct current document.

Official current Normateca:
https://www.loterianacional.gob.mx/Normateca/Sustantivas?id=2

Official SGVO-PRO-05 revision 39:
https://www.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf

The older `svo_p_05.pdf` path is a different document (SVO-PRO-05, revision 38) and is not used as the controlling electronic-draw procedure in this V335. Existing repository evidence matrices already document SGVO-PRO-05 revision 39:
- `research/ORIGEN_v0_3/docs/SGVO_PRO05_REV39_EVIDENCE_MATRIX_20261123.md`
- `research/ORIGEN_v0_3/docs/SGVO_PRO05_REV39_PHYSICAL_EVIDENCE_MATRIX_20261124.md`

Retain the distinction between the document's original emission date (October 2003) and the current revision date (March 2026).

### 1.1 Participation files, signatures and internal data load

Annex 1, printed pages 33–35 (PDF around pages 33–35), provides the highest-value direct operational detail:

- Immediately after each automatic sales closure, the SICAL provider generates and sends Lotería an electronic signature for each participation-sales file and hosts it on Lotería's designated servers.
- The Control de Datos operator decompresses the participation and cancellation sales files, checks they are not damaged and that the corresponding electronic signature is present, then loads those files into Lotería's "Selección de Ganadores" database.
- The system shows gross sales, cancellations and net sales for products other than Tris.
- The procedure requires net sales from SICAL's "Sumario de Sorteo" to match the "Apuestas Consolidadas" report for Mediodía, De las Tres, De las Cinco and De las Siete.
- For night draws it requires gross sales, cancellations and net sales from the imported participation/cancellation files to reconcile to the SICAL "Ventas Diarias" display.
- If net totals differ or source files are damaged, Control de Datos asks the SICAL provider by e-mail and telephone to regenerate the participation and cancellation files with a **new electronic signature** and upload them to Lotería's servers.
- At end of day after 21:00, signed participation and cancellation files for products with sales are written to CD/DVD. The operator signs and delivers the media to the IT/Telecommunications representative for deposit in the safe. That representative also writes, signs and deposits the MJF (Master Transaction File) with its printed electronic-signature form. OIC removes the information for its custody.

**Research implication:** do not accept only the last regenerated file or one final total. Request every original and regenerated version, signatures, timestamps, comparison/reconciliation records, correction request, transfer receipt and the exact version loaded into "Selección de Ganadores". The regeneration policy creates an audit trail that can reveal replaced/corrected source files.

**Day/night distinction:** the procedure has a separate validation rule for De las Tres and other named daytime contests, and a separate night-draw file process. Its explicit note says part of the parallel participation/cancellation-file copy procedure for all products with sales is performed only for night draws. Do not assume the same CD/DVD mechanism was used for De las Tres. Request the day-draw's equivalent archived file, custody proof and current/previous procedure, or an explanation of the difference. Article 9 remains a separate rule describing a per-draw all-participations file.

### 1.2 Draw records explicitly covering Chispazo

SGVO-PRO-05's report/acta matrix explicitly has a Chispazo column and lists:
- CLSBR140 (printed with a space in the matrix) — Reporte "Relación de Ganadores" and electronic signature;
- CLIER195 — Información Básica;
- CLSKR170 — Resultados Obtenidos;
- CS-11 — Números Ganadores de los Sorteos;
- Sumario de Sorteo (cierre de venta) and Sumario de Sorteo;
- Tira de Pesaje.

The procedure states that the daily draw reports are stored on a CD for delivery to the Subdirección de Concursos y Sorteos on the next business day, to be attached to draw acts for custody. It describes CS-11 capture and verbal verification of the winning numbers in front of Lotería and SEGOB representatives; signed copies are attached to the act. The procedure defines the Sumario with contest name/number/date, CDC, closed status, close timestamp, gross sales, cancellations, net sales, winning numbers, winning divisions, winner counts and prize amounts.

**Research implication:** request the act annex and CD package for every Chispazo contest, not merely the public result mask. The sumario and winners' report can reconcile the participation source with the final outcome, while CS-11 and the act provide official winning-number provenance.

## Source 2 — physical controls and sphere measurements

### 2.1 SGVO-PRO-05 physical preparation

The procedure states:
- equipment condition is checked before every draw using daily inspection form **CS-02**; non-compliant equipment or scales are replaced;
- the sphere set is weighed one sphere at a time, in numeric order, in the presence of a SEGOB Inspector and Lotería representatives;
- the signed weight strip records the weight of each sphere and is signed by the weighing responsible person, Subdirección de Concursos y Sorteos representative, General Directorate representative and SEGOB Inspector;
- for Ping Pong spheres: each sphere must be 2.30–3.00 g and max-minus-min must not exceed 0.15 g;
- for Smartballs: each sphere must be 4.25–5.25 g and max-minus-min must not exceed 0.30 g;
- if weight is incorrect, a different case/set is selected; if correct, the strip is signed and attached to the draw act; Lotería and the Inspector verify that the balls deposited in the feeder correspond to the draw.

These are stated control limits. They are not the measured weights of any actual Chispazo draw and must not be substituted for actual per-ball records. Do not infer whether Chispazo used Ping Pong or Smartballs for a given draw without machine and set identifiers.

### 2.2 Chispazo record formats

The official acta matrix indicates CS-11 and the weight strip are retained for Chispazo. CS-11 records draw date, name, contest number, draw time, selected case, result and names/signatures of those who prepare, verify and certify the result. The procedure has CS-02 for daily equipment inspection. Request the original, signed CS-02 and weight strip for every contest, plus attachments, corrections and non-conformance documents.

### 2.3 2022 machines, RFID and ball-set inventory

Official Lotería Nacional Informe de Gestión Gubernamental 2018–2024, pp. 43–44:
https://www.loterianacional.gob.mx/Documentos/Transparencia/InformacionSocialmenteUtil/Informe_Consolidado.pdf

The report states:
- in 2021 an investment project acquired 14 electronic draw machines: 10 Jupiter, 2 Mercury 5 and 2 Mercury 8;
- Smartplay International Inc. delivered them to Lotería on 7-Mar-2022; installation began 8-Mar-2022 and operation/training was completed 10-Mar-2022;
- it reports 10 ball sets for each of Tris, Chispazo, Gana Gato, Melate Retro, Melate, Revancha and Revanchita;
- all machines and spheres have RFID recognition.
- **Internal arithmetic discrepancy:** seven listed products × ten sets each would be 70 sets, while the same report says 60 total sets. Do not assume whether one product is counted differently or the 60 figure is an error. Request the serial/RFID inventory and reconciliation of this discrepancy.

The report does not reveal which individual machine or ball set was used for each Chispazo contest, whether all 10 Chispazo sets remain in service, or the current operational inventory in December 2026.

## Priority PNT / OIC request addendum (Spanish)

**Título:** Archivos de participaciones y cancelaciones firmados, conciliación de Selección de Ganadores, actas y registros físicos por concurso de Chispazo (2019–2026)

**Texto:**

Solicito, respecto de cada concurso de Chispazo Clásico y Chispazo De las Tres realizado del 1 de enero de 2019 al 30 de diciembre de 2026, acceso a copias electrónicas o versiones públicas de los archivos, reportes, firmas, constancias, actas y registros que se describen en el Reglamento de Chispazo (artículos 6, 7, 9, 10 y 15) y en el procedimiento público SGVO-PRO-05 "Sorteos", actualmente publicado en el directorio de normas vigentes con nivel de revisión 38.

### A. Archivo completo de participaciones y cancelaciones
1. Archivo nativo de participaciones y archivo de cancelaciones por concurso, generados por SICAL o por el sistema vigente después del cierre automático de ventas; para el archivo por concurso que contempla el artículo 9, solicito la versión íntegra de todas las participaciones registradas antes del sorteo.
2. Diccionario de datos, layout, versión, sistema fuente y destino, número de registros, tamaño en bytes, fecha/hora de cierre, fecha/hora de generación, fecha/hora de carga a "Selección de Ganadores" y campos que identifiquen concurso y modalidad.
3. Versión pública disociada que conserve la selección numérica comprada, el concurso, modalidad, fecha/hora de registro, estado, importe, tipo de jugada simple/múltiple, canal y los campos operativos no personales. No solicito identidad, contacto, cuenta, domicilio, IP ni datos bancarios de compradores.
4. Como alternativa, tabla por concurso, modalidad y combinación de cinco números del 1–28 que contenga el conteo de participaciones simples compradas. Las jugadas múltiples de 6 y 7 números deberán desglosarse conforme al método documentado y no confundirse con el número de boletos o transacciones.
5. Para cada concurso en que falte un archivo, indicar el sistema consultado, repositorio, fecha de pérdida o baja, política de retención, respaldo, migración y área responsable.

### B. Firmas, versiones originales y regeneradas
6. Firma electrónica y método de verificación de cada archivo de participaciones y cancelaciones, certificados, hash/manifiesto, timestamp y evidencia de validación por Control de Datos.
7. Todos los archivos originales y las versiones regeneradas, cada una con su firma, timestamp, motivo de regeneración y relación con el archivo anterior.
8. Correos, solicitudes telefónicas documentadas, tickets, bitácoras y aprobaciones que ordenaron regenerar archivos por daño, diferencia de totales, retraso u otro problema.
9. Evidencia de qué versión se cargó finalmente a la base de datos "Selección de Ganadores" y qué registros fueron modificados, rechazados, omitidos o recargados.

### C. Conciliación
10. Pantalla/reporte de cierre SICAL ("Sumario de Sorteo" y "Ventas Diarias"), reporte del sistema "Selección de Ganadores", cifras de ventas brutas, cancelaciones y netas, bitácora de comparación y diferencias.
11. Reportes por Chispazo identificados en SGVO-PRO-05: CLSBR140, CLIER195, CLSKR170, Sumario de Sorteo y CS-11, así como sus firmas y los archivos/medios CD que se anexaron a las actas.
12. Acta oficial y anexos completos del concurso, incluyendo las firmas electrónicas y soportes digitales que se mencionan en el procedimiento.
13. MJF (Master Transaction File) de cada fecha, firma electrónica impresa, archivo digital y evidencia de depósito/consulta por el OIC, indicando si incluye la totalidad de transacciones de Chispazo y cómo se vincula con cada concurso.

### D. Custodia
14. Inventario de CD/DVD y otros medios, identificadores de soporte, fechas, tamaños, firmas, registros de recepción/entrega, sellado, depósito, retiro, acceso, copia y traslado.
15. Identificar qué archivos conserva la Dirección de TI, qué entregó al Inspector y qué tomó bajo custodia el OIC, incluyendo repositorio y periodo de retención.
16. Entregar las versiones controladas y aprobadas de SGVO-PRO-05. El ejemplar público aparece con revisión 38, pero el historial de revisiones visible sólo detalla hasta la revisión 37 (diciembre de 2022). Solicito la entrada faltante de revisión 38, su fecha, descripción, autorización y copia maestra firmada; o confirmar si el encabezado nivel 38 es un error documental.

### E. Medición física, máquinas y esferas
17. Por concurso, copia de tira de pesaje individual de las 28 esferas, con peso en gramos, número, tipo de esfera, juego/estuche, código RFID, fecha/hora, báscula utilizada, operador y firmas. Solicito los registros originales y las correcciones, sustituciones o no conformidades.
18. Por concurso, el formato CS-02 de inspección diaria, máquina utilizada, modelo, número de serie, identificación de RFID, juego/estuche de esferas y su RFID, registro de selección/cambio de estuche, ubicación y personas que verificaron la carga.
19. Inventario histórico y vigente de las 14 máquinas reportadas como entregadas por Smartplay en marzo de 2022, su destino, asignación por producto, seriales, RFID, cambios de ubicación, baja y estatus operativo.
20. Inventario de los juegos de esferas de Chispazo: serial, RFID, tipo de esfera (Ping Pong o Smartballs), número/identificación de cada una, fecha de alta, uso, retiro, reemplazo, reparación, incidencias y conciliación del reporte institucional de 10 juegos por producto frente a 60 juegos totales enumerados para siete productos.
21. Mantenimiento preventivo/correctivo, calibración y trazabilidad de básculas, máquinas, sensores, RFID, software/firmware y accesorios. Incluir órdenes de servicio, informes del fabricante, fechas, fallas, piezas sustituidas, pruebas de aceptación y validación posterior.
22. Incidencias CS-09 (si es formato vigente o antecedente equivalente), cambios de estuche, desviaciones de peso, anomalías de captura, mantenimiento, investigaciones, actas circunstanciadas y cualquier medida correctiva antes o después del concurso.
23. Identificación del modelo de máquina y tipo de esfera utilizados para cada concurso de Chispazo, distinguiendo Clásico y De las Tres. Si alguna modalidad no emplea el mismo sistema de máquinas o procedimiento, informar cuál es el procedimiento alterno y entregar sus controles equivalentes.

### F. Búsqueda y entrega parcial
24. Solicito búsqueda en la Subdirección General de Ventas y Operaciones, Subdirección de Concursos y Sorteos, Dirección de Tecnologías de la Información y Telecomunicaciones / Control de Datos, Centro de Monitoreo, unidades custodias del OIC, archivo de actas, área de mantenimiento y unidad administradora de contratos.
25. Si se considera que los archivos de participación son confidenciales, solicito versión pública disociada que preserve números seleccionados, modalidad, concurso y conteos. Si el volumen impide entregar todo, comenzar por todos los concursos de 2026 y 2025, después 2024–2019.
26. Solicito que se informe expresamente si el mecanismo descrito en SGVO-PRO-05 se aplicó a Clásico y De las Tres, con qué diferencia para sorteos de mediodía/de las Tres y noche; no asumir que el proceso de archivo CD/DVD nocturno se aplicó a cada sorteo de las Tres.

La finalidad es un análisis estadístico independiente, agregado y no identificable, así como una auditoría de integridad y trazabilidad física por concurso. No solicito acceso a sistemas productivos ni credenciales ni datos personales.

## Research-ready data model

Create one immutable per-contest record with these linked components:

### Participation file
- contest_id, date, modality, sale_close_timestamp, system_timezone;
- participation_file_sha256, vendor_signature, certificate, signature_validation_status;
- cancellation_file_sha256, signature, size, record_count;
- all-original-and-regenerated versions and their parent/child lineage;
- loaded_to_winner_selection_timestamp, loaded_file_version, rejects/omissions;
- gross_sales, cancellations, net_sales, count of records and count of simple lines, documented definitions;
- custody device ID, CD/DVD media metadata, handover and OIC deposit / transfer receipts.

### Physical set
- draw_machine_model, serial, machine RFID, software/firmware version;
- ball_set_id, case ID, RFID, sphere type, individual sphere serial/RFID;
- 28-number to physical sphere mapping;
- weight_g by ball number, scale ID/calibration, timestamp and signatures;
- CS-02, CS-09 or successor incident report, maintenance and replacement history;
- CS-11, signed acta, video reference, draw official/Inspector sign-offs.

### Analysis gates
1. Verify the original file signature first; independently hash every acquired copy and record source, date, handler and custody. Do not assume an electronic signature is equivalent to SHA-256.
2. Reconcile the original participation count and all cancellations to SICAL close, Selection of Winners import, regenerated files, sumario, net sales and signed report.
3. Preserve every regeneration; do not silently replace a damaged original or take only a latest version.
4. Reconcile all 28 sphere IDs to 28 numbered outcome values for every contest; verify machine/set assignment and each per-ball recorded weight.
5. Analyze physical effects only using pre-draw covariates with prospective, time-stamped locking and holdout. Avoid exploratory fishing and multiple-testing inflation.
6. Sales popularity is separate from physical draw probability. Purchased selections may affect shared-prize exposure, not the probability that a combination is drawn.
7. Keep 4/5 and 5/5 outcomes separately measured against the uniform null. Do not promote a candidate without positive, calibrated prospective evidence and provenance gates.

## Source evidence and limitations

- Official Chispazo regulation (Articles 6, 7, 9, 10 and 15):
  https://loterianacional.gob.mx/Documentos/Legal/ReglamentoJuegos/Reglamento-Chispazo.pdf
- Current normative PDF directory file SGVO-PRO-05, revision header 39:
  https://www.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf
- Official 2018–2024 government management report, machine inventory/delivery:
  https://www.loterianacional.gob.mx/Documentos/Transparencia/InformacionSocialmenteUtil/Informe_Consolidado.pdf

Caveats:
- The SGVO-PRO-05 visible change-history entries stop at revision 37 (Dec-2022), despite the file header stating revision 39. Ask for the controlled source and revision 39 audit trail.
- The procedure states a generic process for product files; verify Chispazo and each modality by actual product code and per-contest logs. Explicit nightly storage language must not be generalized to the earlier De las Tres draw.
- The official management report's seven products × ten sets each does not arithmetically match the stated total of 60 sets. Request the itemized inventory and explanation.
- The 2022 report does not show contest-level use of a machine or a particular sphere set; no RFID or weight data by draw have been obtained.
- The procedure's tolerances are standards, not empirical measurements or evidence of actual compliance.
- Nothing here proves physical bias or predictive edge.
- No PNT/OIC request has been submitted; this is a prepared request.
- Documentation only, no code tests claimed.
- No edits to main, canonical history or V294; no merge.


## Authoritative revision-39 correction and deeper operational evidence

This V335 corrects the earlier draft's accidental use of the similarly named but different `svo_p_05.pdf` revision-38 document. All operative electronic-draw statements below are grounded in **SGVO-PRO-05 revision 39**, the current Normateca entry updated 20-Mar-2026.

### Corrected physical tolerances, calibration and maintenance

- **Smartballs:** 4.25–5.25 g per sphere; maximum difference between heaviest and lightest no greater than 0.30 g.
- **Ping Pong:** 2.30–3.00 g per sphere; maximum difference no greater than 0.15 g.
- If any sphere/set does not meet its standard, the set is changed and weighed again.
- The procedure requires annual calibration of scales used to weigh the spheres, subject to possible frequency changes if the number of draws requiring weighing increases significantly; equipment preventive/corrective maintenance is separately controlled.
- These thresholds are specification limits only, not actual measurements for a contest.

### Participation-file lineage and modality-specific correction loop

Revision 39 describes a more detailed electronic evidence path:
1. Immediately after automatic sales closure, SICAL supplies the electronic integrity signature of each participation file to Lotería's servers.
2. Control de Datos validates the participation and cancellation files (integrity/damage/signature) and loads them into the institutional "Selección de Ganadores" database.
3. For daytime products including De las Tres, the SICAL "Sumario de Sorteo" net sales must reconcile to "Apuestas Consolidadas". For night draws, gross sales, cancellations and net sales in the imported participation/cancellation files are checked against SICAL "Ventas Diarias".
4. If the files are damaged, signatures differ, or totals fail reconciliation, the SICAL provider must regenerate the participation and cancellation files with a **new signature**. The original, each regenerated version, the reason, timestamps, email/phone request, validation result, and exact version subsequently loaded are all important primary evidence.
5. For daytime draws, the procedure describes revalidation after the close and, where a signature changes after a prior deposit, creation of a replacement CD and notification to OIC. Therefore do not treat De las Tres as having no custody trail merely because the nightly CD/DVD/MJF routine has a different schedule.
6. For night draws after 21:00, participation/cancellation files and signatures plus the MJF (Master Transaction File) are written to CD/DVD, signed and sent through IT to secure storage for OIC custody. Do not assume every daytime draw uses this exact nightly MJF handling.
7. The procedure also requires a weekly Monday–Sunday DVD containing electronic draw reports and signatures for delivery to the responsible draw area to be attached to the acts.

### Complete Chispazo report/acta package

The revision-39 attachment matrix lists Chispazo records including:
- Sumario de Sorteo (cierre de venta);
- CS-11 — Números Ganadores de los Sorteos;
- Sumario de Sorteo;
- Tira de Pesaje;
- CLSBR140 — Relación de Ganadores and electronic signature;
- CLIER195 — Información Básica;
- CLSKR170 — Resultados Obtenidos;
- CLSAR110 — Máscara de Premios / winning mask.

Request these exact identifiers, not approximate filenames, plus all source media, signatures, CD/DVD weekly packages and acta attachments. The sumario contains contest/date/status/close time, gross/cancellations/net, drawn numbers and prize-tier winner counts/amounts. It provides cross-checks between the participation dataset, settlement and declared result.

### Physical-control expansion

- The procedure calls for CS-02 daily equipment inspection, signed weighing strip, CS-11 number capture, and room attendance form CS-12.
- It mandates recording from sphere weighing through the electronic draw, with the edited draw-only recording attached to the acta. Request both the full original and edited segment, original metadata and custody trail.
- Scale calibration is separate from machine preventive/corrective maintenance and should be linked to each contest's actual measurement instrument.
- A complete per-contest data package must distinguish the machine, ball set/case, sphere type, mapping of printed numbers to physical spheres, all 28 individual readings, scale calibration, substitutions, times and signatures.

### Corrections to the priority PNT request

In the preceding Spanish request:
- use **SGVO-PRO-05 revision 39**, not SVO-PRO-05 revision 38;
- replace the old PDF URL with the `sgvo_pro_05.pdf` URL above;
- replace the approximate report code “CLSB R140” with **CLSBR140**;
- also request **CLSAR110**;
- request the complete revision-39 procedure and the change-control records for rev. 38 (July 2024) and rev. 39 (March 2026), but do not claim a missing revision 38/39 changelog row;
- use the corrected Smartballs range 4.25–5.25 g, not 4.2–5.2 g;
- expressly request records of replacement CDs and OIC notices after a daytime signature change, in addition to nightly DVD/MJF custody.

### Current and previous evidence linkage

The existing ORIGEN evidence work already has a physical intake validator and independent manifest specifications. This V335 therefore does not introduce another parser or repeat the physical validator. It directs the acquisition package into existing fail-closed gates:
- `PHYSICAL_SPHERE_INTAKE_VALIDATOR_V1.md`: 28-row completeness, unique physical sphere IDs, 1–28 mapping, timezone-aware pre-close set assignment/measurement/mapping, and calibration interval checks;
- `PHYSICAL_EVIDENCE_INTAKE_PROTOCOL_V1.md` and `PHYSICAL_EVIDENCE_MANIFEST_V1_CONTRACT_20261123.md`: quarantine and original-byte evidence expectations;
- `SGVO_PRO05_REV39_EVIDENCE_MATRIX_20261123.md` and `SGVO_PRO05_REV39_PHYSICAL_EVIDENCE_MATRIX_20261124.md`: already established policy-to-evidence mappings.

No new software tests are claimed in this document. Once real records arrive, first run the existing intake/manifest validators, quarantine structural failures, independently verify signatures and custody, and only then preregister statistical work.
