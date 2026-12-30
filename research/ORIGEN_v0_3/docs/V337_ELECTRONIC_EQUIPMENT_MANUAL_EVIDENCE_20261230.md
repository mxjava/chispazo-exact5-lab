# V337 — SGVO-MAN-02 Electronic Equipment Evidence Chain (2026-12-30)

## Executive finding

An official Lotería Nacional Normateca project catalogue exposed a draft of **SGVO-MAN-02, Manual de Apoyo para la Operación de Sorteos y Equipos Electrónicos**, project file `sgvo_man_02p.pdf`, open for comments from 23-Feb-2026 through 04-Mar-2026. The PDF header says June 2011, revision 09, and classifies the manual as **RESERVADO**. The current SGVO-PRO-05 electronic-draw procedure explicitly references SGVO-MAN-02 as the supporting manual for electronic equipment.

The surfaced draft is relevant to Chispazo specifically: its annex catalogue names Chispazo electronic equipment, its schedule identifies both Chispazo De las Tres and Chispazo Clásico, and its non-operational record requirements describe daily equipment inspection (CS-02), individual weighing of the 28 Chispazo spheres, printed individual readings/statistics and signed review of the weight strip.

This is a powerful evidence lead, but its status requires resolution: the public copy appears in the **PROJECT** directory and is marked **RESERVADO**. The project listing does not prove that revision 09 was approved, that the version is current, or that its content is the one used for every contest. We do not reproduce confidential equipment controls or settings here. The acquisition objective is to obtain safe, non-sensitive per-contest records and approval/classification metadata.

## 1. Source status and legal/administrative caveat

Official Normateca project catalogue:
https://www.loterianacional.gob.mx/Normateca/Proyectos?id=0

Official project PDF:
https://www.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/PROYECTO/sgvo_man_02p.pdf

Current approved substantive standards index:
https://www.loterianacional.gob.mx/Normateca/Sustantivas?id=2

Current SGVO-PRO-05 revision 39, which references SGVO-MAN-02:
https://www.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf

Facts established from the official catalogue and file:
- The project catalogue lists “Manual de Apoyo para la Operación de Sorteos y Equipos Electrónicos”, issuing area Subdirección General de Ventas y Operaciones, from 23-Feb-2026 to 04-Mar-2026, filename `sgvo_man_02p.pdf`.
- The PDF cover identifies SGVO-MAN-02, original issue June 2011, revision level 09, DN-07 Version 09, and type RESERVADO.
- The official project PDF contains annexes for electronic equipment that explicitly include Chispazo.
- The current SGVO-PRO-05 revision 39 procedure references SGVO-MAN-02. The current approved standards index reviewed does not list SGVO-MAN-02 as a separate current approved item by name.
- The visible control-change table in the project PDF contains earlier revisions; the 2026 project listing alone does not establish that revision 09 was approved in 2026.

Therefore ask Lotería to confirm: (a) whether revision 09 was approved; (b) the approval and effective dates; (c) whether it was replaced by a new manual; (d) which version governed each contest; (e) the legal grounds and scope of its reserved classification; and (f) whether non-sensitive extracts or data records can be disclosed.

## 2. Chispazo-specific evidence identified

The manual contains three classes of relevant evidence without requiring publication of confidential operating instructions:

### A. Product and draw schedule
- Chispazo is explicitly listed in the electronic-equipment annex.
- The schedule separately identifies Chispazo De las Tres at 15:00 and Chispazo Clásico at 21:00.
- Preserve separate contest/modality IDs and never merge the 15:00 and 21:00 records.
- The manual also refers to distinct equipment families/annexes; its general references are not proof which individual machine serial was used at a particular contest.

### B. Per-draw sphere weighing and inspection
- The supporting annex defines a 28-sphere set for Chispazo.
- It describes weighing every sphere for electronic draws, recording individual readings, producing set-level statistics (count, average, maximum, minimum and range), and printing a weight strip.
- The strip is signed/rubricated by the weighing operator and reviewed by the Inspector and Lotería representatives.
- The inspection/quality evidence includes daily equipment-check format CS-02.
- The manual's weight record provides the actual values needed for the existing ORIGEN intake schema, but no real per-contest strip has yet been obtained.

### C. Equipment identity and configuration governance
- The manual has product-specific equipment annexes and says operational configuration may be adapted for an event. We do not quote control positions, exact parameter settings or button sequences from a document marked RESERVADO.
- For statistical intake, the relevant safe records are the machine model/serial, equipment identity, sphere-set/case ID, versioned configuration record ID/hash, authorized change record, test/inspection outcome, timestamps and responsible roles.
- Exact sensitive settings should be reviewed, if needed, by an authorized independent auditor or the OIC/SEGOB under appropriate controls; the public dataset can carry a redacted configuration ID/hash and a compliance/deviation status.

## 3. Existing ORIGEN validation — do not duplicate

The repository already contains `research/ORIGEN_v0_3/src/origen/physical_intake.py` and `PHYSICAL_SPHERE_INTAKE_VALIDATOR_V1.md`. The validator fails closed on core structural errors, including:
- exactly 28 records for a contest;
- unique physical sphere IDs and exact printed-number coverage 1–28;
- consistent machine, set, sphere type and source identity across the contest;
- timezone-aware timestamps and assignment, measurement and mapping available before the draw-close cutoff under the current contract;
- calibration certificate hashes and validity interval covering the measurement;
- positive mass values, units and measurement resolution;
- quarantine labels rather than inferred repairs.

The validator expressly does not authenticate original sources, signatures, timestamps or calibration certificates. Independent documentary verification remains mandatory. V337 adds no new software code and does not claim tests.

## 4. Targeted access request (Spanish) — SGVO-MAN-02, CS-02 and per-contest evidence

**Título:** Estatus aprobado y clasificación de SGVO-MAN-02; registros no sensibles de equipo electrónico, inspección y pesaje de Chispazo por concurso (2019–2026)

**Texto:**

En el catálogo oficial de Proyectos Normativos aparece el proyecto `sgvo_man_02p.pdf`, denominado “Manual de Apoyo para la Operación de Sorteos y Equipos Electrónicos”, clave SGVO-MAN-02, cuya portada indica revisión 09 y tipo RESERVADO, con periodo de consulta pública del 23 de febrero al 4 de marzo de 2026. Asimismo, el procedimiento vigente SGVO-PRO-05 hace referencia a dicho manual.

Solicito:

1. Confirmar si SGVO-MAN-02 revisión 09 fue aprobado. En caso afirmativo: acta/acuerdo de aprobación, autoridad, fecha, entrada en vigor, versión controlada, unidad responsable, cambios frente a la versión anterior y constancia de publicación o difusión. En caso negativo, indicar qué versión/manual aprobado se encontraba vigente y cuál se aplicó para cada sorteo.
2. Respecto de `sgvo_man_02p.pdf`, entregar el expediente de consulta: comentarios, matriz de atención, dictamen regulatorio, acta del comité, autorización, rechazo o sustitución, y la versión final no reservada o versión pública que legalmente pueda divulgarse.
3. Entregar la resolución o acuerdo de clasificación que determina que el manual es RESERVADO, fecha, plazo, autoridad que clasificó, prueba de daño y alcance de las secciones clasificadas. Solicito que no se nieguen los registros no sensibles por el solo hecho de que el manual contenga instrucciones reservadas.
4. Por cada concurso de Chispazo Clásico y De las Tres, del 01-01-2019 al 30-12-2026, entregar el formato CS-02 de inspección diaria de equipo, versión pública, con fecha/hora, concurso/modalidad relacionada cuando exista, identificación del equipo por modelo y número de serie o ID disociado, estado de inspección, anomalías, sustituciones, autorizaciones, resultado de aceptación y cargos de los responsables.
5. Por cada concurso, entregar la tira original de pesaje de las 28 esferas de Chispazo, incluyendo las 28 lecturas individuales, número asignado a cada esfera, fecha/hora del pesaje, unidad de medida, identificación de la báscula, certificado de calibración vigente y estadísticas impresas del conjunto (número de objetos, promedio, máximo, mínimo y rango). Solicito copias fieles con firmas/rúbricas visibles en versión pública, protegiendo datos personales no necesarios.
6. Por cada concurso, identificar el juego/estuche de esferas, tipo/modelo de esferas, identificadores físicos disponibles (serie/RFID en versión pública disociada), máquina utilizada (modelo y serial/ID disociado), fecha/hora de asignación y verificación de correspondencia de esferas con el sorteo. No solicito diagramas internos, credenciales, detalles de seguridad ni instrucciones para manipular equipos.
7. Entregar el resultado documental de la inspección, pesaje, calibración y mantenimiento: aprobado/no aprobado, desviación, reemplazo de estuche/esferas/máquina/báscula, causa, corrección y autorización. Si existió cambio de estuche después del cierre de venta, solicito registrar sus tiempos y el estuche finalmente usado, sin divulgar controles reservados.
8. Entregar inventario histórico y vigente de máquinas y juegos de esferas asignables a Chispazo, con altas/bajas, serie o ID disociado, RFID tokenizado, modelo, tipo, fechas de uso, mantenimiento, reparación y retiro. No inferir qué equipo se usó en un concurso a partir de inventario general.
9. Entregar órdenes y certificados de calibración de las básculas utilizadas para el pesaje de Chispazo, su trazabilidad metrológica, incertidumbre/resolución, vigencia por fecha de medición, ajustes y reparaciones.
10. Entregar registros de mantenimiento preventivo/correctivo, fallas, incidentes y sustituciones de máquinas, estuches, esferas, sensores y básculas que afectaron o pudieron afectar sorteos de Chispazo, junto con sus fechas, concursos afectados y acciones correctivas.
11. Para cada concurso, indicar la versión/ID del registro de configuración de producto y equipo que fue autorizada y aplicada; entregar el hash o identificador del archivo, bitácora de cambios y resultado de comprobación de cumplimiento, con los valores sensibles redactados en la versión pública. Si resulta necesario conocer parámetros exactos para una auditoría de integridad, solicito que se pongan a disposición del OIC/SEGOB o de un perito independiente autorizado, mediante mecanismo supervisado, sin publicación irrestricta.
12. Entregar el archivo audiovisual original desde el pesaje hasta el sorteo y la versión editada que se anexa al acta, con metadatos, identificador de concurso, fecha/hora, duración, hash de cada archivo y constancia de custodia, en versión pública cuando proceda.
13. Si algún registro no existe, no se conservó o no está vinculado por concurso, indicar la unidad/repositorio consultado, periodo disponible, política de retención, acto de baja, migración, respaldo y responsable institucional.
14. Realizar búsqueda en Subdirección de Concursos y Sorteos, área responsable del procedimiento SGVO-PRO-05, Dirección de Tecnologías de la Información y Telecomunicaciones, Control de Datos, Centro de Monitoreo, área custodiante de actas, mantenimiento y Coordinación de Archivos.

Solicito entrega escalonada: 2026 y 2025 primero, después 2024–2019. No solicito acceso a sistemas productivos, credenciales, procedimientos de operación detallados ni información que permita interferir con equipos o sorteos. Acepto versiones públicas y datos técnicos reducidos a identificadores, mediciones, marcas temporales, resultados de inspección y evidencia de integridad.

## 5. Per-contest fields to add to the existing intake manifest

Do not replace or weaken the existing validator. Map incoming records into the existing schema and separately preserve:
- `equipment_manual_key`, `manual_revision`, `approval_status`, `effective_from`, `effective_to`;
- `draw_machine_model`, `draw_machine_serial_or_token`, `equipment_id`;
- `sphere_set_id`, `case_id`, `sphere_type`, sphere RFID tokens and 28 sphere IDs;
- `inspection_record_id`, CS-02 hash, result, time and authorized role signatures;
- `weighing_strip_hash`, 28 individual masses and mapping, set statistics, signer roles and timestamps;
- `scale_id`, calibration certificate/hash, validity, uncertainty and resolution;
- `equipment_config_id`, version, hash, authorized change-log reference and conformity result; do not publish sensitive parameter values;
- `equipment_change_or_replacement_id`, prior/new set/machine, reason, time, approval and contests affected;
- `maintenance_record_id`, incident class, service date, components changed and acceptance result;
- original and edited draw video hashes, metadata and custodian events.

Temporal rule: the current ORIGEN physical intake validator requires the physical assignment, measurement and number mapping to be strictly pre-close. If the actual workflow weighs after sales close (as other procedure sections indicate may happen), preserve that fact and quarantine the measurements for any pre-close prediction model. Such post-close measurements may still support a post-event forensic fairness audit, but not a pre-close forecast.

## 6. Exact relevance to the research objective

1. **Data integrity:** manual revision/effective dates and CS-02 help determine what equipment-control rules applied to each contest.
2. **Physical fairness:** actual 28-ball measurements, mapping, machine identity, calibrations, changes and anomalies are inputs to a physically motivated null model.
3. **Pre-close prediction eligibility:** only information demonstrably available before the relevant forecast cutoff may enter a prospective model. Post-close weighing cannot be used to claim pre-close predictive power.
4. **Auditability:** each contest can be checked for complete set, correct mapping, calibration validity, inspection and change history, then tied to CS-11, acta and video.
5. **No edge claim:** a manual's settings, limits or existence do not establish bias. A measured effect requires authenticated contest-level source records and prospective calibrated performance against the exact uniform null.

## 7. Source evidence and limitations

- Project catalogue: https://www.loterianacional.gob.mx/Normateca/Proyectos?id=0
- SGVO-MAN-02 project PDF: https://www.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/PROYECTO/sgvo_man_02p.pdf
- Current standards index: https://www.loterianacional.gob.mx/Normateca/Sustantivas?id=2
- Current SGVO-PRO-05 revision 39: https://www.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf
- Existing validator: `research/ORIGEN_v0_3/src/origen/physical_intake.py` and `research/ORIGEN_v0_3/docs/PHYSICAL_SPHERE_INTAKE_VALIDATOR_V1.md`.

Limits:
- The project PDF is labeled RESERVADO and its approved status after the March 2026 consultation is not established.
- The document is a normative/operational source, not a draw-specific measurement or proof of compliance.
- No CS-02, original 28-reading strip, scale certificate, machine serial/RFID, sphere-set ID, per-draw configuration audit, maintenance log or video original was acquired.
- No evidence of actual physical bias or predictive advantage.
- No information request has been submitted.
- Documentation only. No new software or tests claimed.
- No edits to `main`, canonical history or V294; no merge.