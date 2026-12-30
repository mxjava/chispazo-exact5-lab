# V338 — Integrated Chispazo Records Acquisition Package (2026-12-30)

## Purpose and priority

This document consolidates the highest-value requests from V329–V337 into two coordinated, ready-to-submit information requests: one to Lotería Nacional and one to its OIC custody function. It is designed to obtain the actual purchased combinations and draw-specific physical provenance, rather than more generic public statistics.

**Priority 1:** the per-contest complete participation file required by Article 9 of the Chispazo regulation, after sales closure and before the draw, with signature and OIC deposit evidence.
**Priority 2:** per-contest 28-sphere weighing strips, machine/set identity, inspection, CS-11, Acta and audiovisual evidence.
**Priority 3:** source-file reconciliation, SICAL signatures/regenerations, sales cubes, CA-01–CA-08 monitoring records and SILNI/GRP accounting.
**Priority 4:** provider identity, approved manuals and continuity/transition after 30-Sep-2026.

Nothing in the cited public procedures proves that all requested records are still preserved or that each control was executed. The purpose of these requests is to establish actual availability, completeness and custody.

## 1. Evidence basis

### 1.1 Complete participation file before each draw
- Chispazo regulation currently listed by Lotería's Marco Jurídico: Articles 6, 7, 9, 10 and 15. Article 9 describes the post-close all-participations file, integrity signature and deposit under OIC-controlled custody. Articles 6–7 describe the electronic record and selected numbers on the ticket. Lotería's framework reports last reform 07-Mar-2012; ask it to confirm the applicable consolidated text and later instructions.
- Official regulation: https://loterianacional.gob.mx/Documentos/Legal/ReglamentoJuegos/Reglamento-Chispazo.pdf
- Legal framework: https://www.loterianacional.gob.mx/Home/MarcoJuridico

### 1.2 Current electronic-draw procedure
- SGVO-PRO-05, revision 39, DN-07 v09, current Normateca listing last updated 20-Mar-2026.
- Correct current PDF: https://www.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf
- Describes post-close participation/cancellation files and electronic signatures; Control de Datos verification/import into Selección de Ganadores; reconciliation to SICAL sumarios; regeneration with new signatures on damage/mismatch; daytime correction/CD replacement/OIC notices; nighttime DVD/MJF custody; weekly DVD evidence; Chispazo acta artifacts and signed physical records.
- Chispazo attachment identifiers include CLSBR140, CLIER195, CLSKR170, CLSAR110, CS-11, Sumario de Sorteo, Sumario de cierre and Tira de Pesaje.

### 1.3 SICAL sales and monitoring records
- SGAF-PRO-46: daily sales files, Sales Cubes New/Records/Gems and reprocessing/validation.
- SGAF-INT-48: SICAL daily interfaces, MD5, agency-side server/contingency copies and daily sales verification.
- SGAF-PRO-25: TXT sales/commission/prize records, signed product balances, SILNI validation, GRP accounting and bank reconciliation.
- SGAF-PRO-47, published 15-Dec-2026: CA-01 hourly sales/cancellations/payments, CA-02 communications, CA-03 system status, CA-04 incidents, CA-06 interface reports and CA-07/08 risk/root-cause records.
- Official Normateca: https://comercializadores.loterianacional.gob.mx/Normateca/Sustantivas?id=2

### 1.4 Physical evidence
- SGVO-PRO-05 rev39 and its cited manual SGVO-MAN-02 require/describe electronic-draw equipment inspection, individual sphere weighing and signed strips, calibration and maintenance, CS-02, CS-11, CS-12, Acta and recording.
- SGVO-MAN-02 revision 09 surfaced in the official project catalogue as `sgvo_man_02p.pdf`, consultation 23-Feb–04-Mar-2026. Its cover classifies it RESERVADO. Its approval/effective status is not established, so request status and non-sensitive per-draw evidence only; do not disclose confidential operating instructions.
- Project PDF: https://www.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/PROYECTO/sgvo_man_02p.pdf
- Existing ORIGEN physical intake validator: `research/ORIGEN_v0_3/src/origen/physical_intake.py`; do not create a second validator.

### 1.5 Provider continuity
- Contract 186-2024 / C-2024-00134979 for IGT joint venture is publicly listed as 01-Nov-2024 to 30-Sep-2026. No successor provider after 30-Sep-2026 has been established.
- SGVO-PCC-01 revision03 current plan updated 20-Mar-2026 contemplates Lotería staff operating SICAL at an alternate site and requesting provider technical support; it does not identify the provider after the old contract.
- SAF-MAN-13 approved predecessor manual last updated 31-Mar-2022. Draft SGAF-MAN-13 project listed for comments 13–19 Mar-2026; approval not established.

## 2. Request A — Lotería Nacional (single integrated request, Spanish)

**Título:** Archivos íntegros de participaciones, cancelaciones, resultados y evidencia física por concurso de Chispazo; SICAL, custodia y continuidad operativa (2019–2026)

**Texto listo para presentar:**

Solicito acceso, en formato electrónico reutilizable y en versión pública cuando corresponda, a los archivos, bases, reportes, firmas, bitácoras, actas, anexos y constancias existentes relacionados con todos los concursos de **Chispazo Clásico y Chispazo De las Tres** del periodo 01-01-2019 al 30-12-2026. Solicito que cada entrega identifique concurso, fecha, hora, modalidad, sistema fuente, unidad responsable, número de registros, formato, tamaño y periodo cubierto.

### A. Archivo completo de participaciones (prioridad máxima)
1. Para cada concurso, el archivo íntegro de todas las participaciones registradas que el artículo 9 del Reglamento de Chispazo prevé generar inmediatamente después del cierre de ventas y antes de la extracción, así como sus copias de consulta, respaldo, migración o restauración.
2. Layout, diccionario, esquema, versión, catálogo de campos, unidades de registro y sistema fuente/destino. Identificar los campos que obren para número de concurso, modalidad, fecha/hora de registro, combinación seleccionada, jugada simple/múltiple, cantidad de combinaciones simples, importe, canal, estado, cancelación, devolución, reverso y fecha/hora del cierre.
3. Versión pública disociada que conserve las cinco cifras seleccionadas, modalidad, concurso, timestamp operativo, estado y unidad de participación; suprimir nombre, contacto, domicilio, cuenta, IP, datos bancarios y cualquier identificador de persona. No solicito información personal de compradores.
4. Si no es posible entregar el archivo por participación, entregar tabla por concurso, modalidad y combinación de cinco números (01–28) con conteo de participaciones simples vendidas. Incluir los ceros si el sistema permite esa extracción. Desglosar jugadas múltiples de 6 o 7 números en sus combinaciones simples con el algoritmo documentado.
5. Por cada concurso sin archivo, informar sistema y repositorios consultados, periodo disponible, fecha/motivo de baja, depuración o pérdida, política de conservación, respaldos y migraciones.

### B. Firmas, regeneraciones y custodia del archivo
6. Firma electrónica original de cada archivo, certificado o identidad de firma, método/algoritmo de validación, hash/manifiesto, sello de tiempo, fecha/hora de cierre, generación y recepción, tamaño y conteo de registros.
7. Todas las versiones originales y regeneradas de participación/cancelación, cada firma y hash, parent/child lineage, hora de generación y carga, motivo de regeneración, usuario/área responsable y resultado de validación.
8. Correos, tickets, solicitudes de retransmisión, bitácoras, comparaciones y aprobaciones por daño, firma ausente/diferente, retraso o diferencia de ventas; identificar la versión exacta cargada finalmente a Selección de Ganadores y los registros rechazados/omitidos.
9. Inventario de medios (CD/DVD/USB u otros), recibos de entrega, recepción, sellado, depósito, ubicación archivística, acceso, consulta, retiro, copia y transferencia; distinguir lo que conserva TI, lo entregado al Inspector y lo que recibió el OIC.
10. MJF (Master Transaction File), sus firmas y el vínculo por fecha/concurso; indicar con precisión si contiene la totalidad de transacciones de Chispazo o sólo una parte. Explicar diferencias de custodia entre De las Tres y Clásico; no asumir que el flujo nocturno aplica idénticamente al sorteo de las 15:00.

### C. Conciliación de ventas y resultados
11. Por concurso: Sumario de Sorteo (cierre de venta), Sumario de Sorteo, Apuestas Consolidadas y Ventas Diarias; ventas brutas, cancelaciones, devoluciones, reversos, netas, transacciones y participaciones, con definiciones y conciliaciones.
12. Reportes Chispazo CLSBR140, CLIER195, CLSKR170 y CLSAR110, CS-11, tiras de pesaje y los anexos digitales que se adjuntaron al Acta. Entregar el acta oficial completa conforme al artículo 15 y sus firmas, anexos y constancias de custodia.
13. Resultados de comparación entre SICAL, Selección de Ganadores, archivos de participaciones/cancelaciones, Sales Cubes, SILNI y GRP; diferencias, correcciones, ajustes y constancias de aceptación.

### D. Evidencia física por concurso
14. Para cada concurso, tira de pesaje original con las 28 lecturas individuales, número impreso asignado, unidad, estadísticos del conjunto, fecha/hora, identificación de la báscula, certificado de calibración vigente, resolución/incertidumbre cuando exista y firmas/rúbricas de revisión.
15. Formato CS-02 de inspección diaria, resultado de aceptación, anomalías, sustitución de equipo o estuche, autorización y marcas de tiempo. Vincularlo al concurso/modalidad si el registro lo permite.
16. Identificación por concurso de máquina (modelo/serial o token disociado), juego/estuche, tipo de esfera, IDs físicos/RFID tokenizados, asignación del número impreso a la esfera física y fecha/hora de carga/verificación. No inferir el equipo desde inventario general.
17. Registros de mantenimiento preventivo/correctivo, calibración, fallas, reparaciones, cambios de esfera/estuche/máquina/báscula, no conformidades, CS-09 o equivalente, causa, concurso afectado y aceptación posterior.
18. Video original íntegro desde pesaje hasta extracción, y versión editada incorporada al Acta, con hash, metadatos, fecha/hora, duración y custodia. Si la copia íntegra está reservada, entregar su existencia, metadatos no sensibles, hash, duración y fundamento de reserva.
19. Inventario histórico por producto de máquinas y juegos de esferas, altas/bajas, series/RFID tokenizadas, reparaciones y asignaciones. Entregar reconciliación de diferencias internas que existan en los inventarios publicados.

### E. Manuales y estatus de reserva
20. Versión aprobada, vigente y controlada de SGVO-PRO-05 rev39 y de SGVO-MAN-02; para SGVO-MAN-02, confirmar si revisión 09 fue aprobada después de la consulta pública 23-Feb–04-Mar-2026, fecha de aprobación/entrada en vigor, autoridad, acta, control de cambios y versión aplicable a cada concurso.
21. Del proyecto SGVO-MAN-02 `sgvo_man_02p.pdf`, comentarios recibidos, matriz de respuestas, aprobación/rechazo, dictamen regulatorio y resolución de clasificación RESERVADO, prueba de daño, autoridad, alcance y plazo. Solicito versión pública o extractos no sensibles y, en todo caso, los registros objetivos de inspección, pesaje, calibración, máquina/estuche, incidencias y cumplimiento.
22. Para el manual de operación con el prestador SICAL: entregar la versión final aprobada que aplicó en 2026. Respecto del borrador SGAF-MAN-13 `sgaf_man_13p.pdf` consultado 13–19 Mar-2026, informar si fue aprobado; remitir acta COMERI, comentarios/matriz, clave final, fecha de vigencia o informar qué versión anterior permaneció vigente.

### F. SICAL, cubos y monitoreo operativo
23. Archivos diarios de ventas/cancelaciones por producto y modalidad, layouts y versiones, incluidos equivalentes de `CHISPAZO_SALES_*.PAP` y sidecars MD5, así como `daily_sales.txt`, `instant_daily_sales.txt`, `agent_location.txt`, `device_location.txt` e `instant_products.txt` o nombres vigentes.
24. Exportaciones existentes de Cubo de Ventas Nuevo, Cubo de Ventas (Registros) y Cubo Gems para Chispazo; fecha, modalidad, canal, agente/dispositivo, ventas brutas, cancelaciones, netas, transacciones y participaciones, con diccionario y unidad de conteo.
25. Registros CA-01 a CA-08 establecidos en SGAF-PRO-47, especialmente CA-01 horario de ventas/cancelaciones/pagos, CA-02 comunicaciones, CA-03 estado de sistemas, CA-04 incidencias, CA-06 interfaces, CA-07 riesgos y CA-08 causas raíz; con producto/modalidad, fecha/hora y periodos disponibles.
26. Interfaces recibidas, firmas, MD5, bitácoras SFTP/SILNI, errores/rechazos/retransmisiones, reportes de cierre, re-procesamiento y revisión mensual de incidentes; exportaciones de TXT transaccionales, balances firmados por producto, validaciones SILNI, pólizas GRP y conciliaciones bancarias conforme a SGAF-PRO-25.

### G. Proveedor, contrato y continuidad
27. Identificar proveedor/operador y contrato que sustentó SICAL en 30-09-2026, 01-10-2026 y 15-12-2026; entregar contratos, convenios modificatorios, prórrogas, adjudicaciones, órdenes de servicio, contratos puente, anexos, SLA y administradores del contrato. Si no hubo cambio, identificar el título contractual vigente.
28. Contrato 186-2024 / C-2024-00134979, entrega-recepción, cierre, transición, migración, inventarios de aplicaciones/bases/repositorios/firmas, respaldos, pruebas de aceptación, pendientes y constancias de continuidad desde 01-10-2026.
29. Declaratorias y simulacros de contingencia conforme a SGVO-PCC-01, activación de sede alterna, personal de Lotería, apoyo del proveedor, incidentes y notificaciones al OIC/SEGOB; si no hubo activación, informar el periodo/repo consultado.
30. Identificación de actual custodio de cada clase documental (archivo de participaciones, cancelaciones, firmas, MJF, CA logs, cubos, tiras de pesaje, videos, actas, inventario físico) y unidad que puede producir exportaciones históricas.

### H. Búsqueda, protección de datos y entrega escalonada
31. Solicito búsqueda documentada en Dirección de TI y Telecomunicaciones, Control de Datos, Centro de Monitoreo, Subgerencia de Operación de Sistemas de Sorteos Electrónicos, Departamento de Desarrollo de Sorteos Electrónicos, Dirección de Operación de Concursos, Juegos y Sorteos, Subdirección de Concursos y Sorteos, Dirección de Ventas de Lotería Electrónica, Recursos Financieros, Crédito y Cobranza, Gerencia de Sistemas, Gerencia de Adquisiciones, Coordinación de Archivos, administrador del contrato y áreas custodias del OIC.
32. Para cada unidad, informar repositorios y sistemas consultados, periodo de búsqueda, responsable por cargo, resultado y causa documentada de faltantes.
33. No solicito datos personales, credenciales, contraseñas, llaves privadas, topología sensible, instrucciones de operación reservadas ni acceso a sistemas productivos. Acepto versión pública, seudonimización, tokenización y entrega de metadatos/valores no sensibles. La clasificación de un manual no debe extenderse automáticamente a los archivos de datos, mediciones, sumarios y controles no sensibles.
34. Si el volumen impide una sola entrega, solicito bloques comenzando por 2026 y 2025, luego 2024–2019; la falta de uno o varios bloques no debe detener la entrega de los restantes. Si algún dato requiere una extracción nueva, entregar primero los archivos y reportes ya existentes y distinguir claramente qué no existe.

La finalidad es una investigación estadística independiente y no identificable sobre combinaciones adquiridas e integridad/condiciones físicas por concurso. No se busca identificar compradores ni interferir en la operación de los sorteos.

## 3. Request B — OIC custody records (coordinated request or internal referral)

**Título:** Custodia de medios y archivos de participaciones Chispazo, firmas electrónicas y evidencia de integridad por concurso (2019–2026)

**Texto sugerido:**

Con fundamento en el artículo 9 del Reglamento de Chispazo, que describe el depósito del archivo de participaciones y de su firma electrónica en un medio de almacenamiento bajo custodia indicada del Órgano Interno de Control, solicito acceso a los registros existentes que obren en el OIC o en la unidad institucional que haya recibido formalmente dicha custodia:

1. Inventario por concurso de medios recibidos (CD/DVD/USB u otro), fecha/hora, identificador, tamaño, número de archivos, número de registros/participaciones, modalidad, sello/hash/firma y localización archivística.
2. Acuses y actas de entrega, recepción, sellado, depósito, acceso, apertura, consulta, copia, retiro, transferencia, devolución y cambio de custodio.
3. Método y resultado de verificación de firma electrónica por archivo, certificados, manifiestos, sello temporal y reportes de integridad.
4. Copias o extracciones disociadas del archivo íntegro de participaciones por concurso con las cinco cifras seleccionadas preservadas; alternativamente, conteos por concurso/modalidad/combinación de cinco números.
5. Reportes de auditoría, revisiones o incidencias sobre medios faltantes, ilegibles, dañados, regenerados, sustituidos o con diferencia de hash/firma.
6. Políticas de retención, ubicación, preservación, digitalización, migración y destrucción; transferencias al archivo institucional o a proveedor externo.
7. Identidad de la unidad/cargo que conserva hoy los originales y la base legal/administrativa para esa custodia.
8. Si el OIC no es sujeto obligado autónomo para esta petición o los documentos obran en otra unidad, solicito que la petición se canalice o se identifique la unidad competente dentro de Lotería Nacional.

Solicito protección de datos personales y entrega en versión pública disociada. No solicito llaves privadas, códigos de acceso ni detalles de seguridad física.

## 4. Recommended staged delivery and immediate validation

Stage 1 (smallest high-value package): latest 20 contests of each modality in 2026, each with participation file, cancellation file, signature, record count, file size, sale-close time, data-load reconciliation, acta, CS-11 and per-draw weigh strip.

Stage 2: all 2025 and 2024 contests; same fields, plus all regeneration lineages, calibration, equipment identity, CS-02, CS-12, maintenance and video metadata.

Stage 3: 2019–2023 historical archive and migration/retention evidence; fill missing periods and explain system/version transitions.

Stage 4: all available daily sales/cube, CA-01–08, SILNI/GRP records and provider continuity artifacts.

Upon receipt, ORIGEN must first:
1. preserve original bytes read-only; compute SHA-256 independently; retain source metadata, receipt timestamp, media, handler and custody event;
2. verify the original electronic signature using the proper certificate/trust policy; do not equate a declared hash with a valid digital signature;
3. validate participation/cancellation counts, sale close and exact file version imported into Selección de Ganadores;
4. reconcile sales gross/cancel/net across SICAL sumario, participation/cancellation files, Apuestas Consolidadas, cubes, SILNI, balances and GRP;
5. preserve all regenerated versions, never overwrite the original;
6. for physical files, run the existing 28-sphere intake validator, quarantine any mapping/time/calibration inconsistency, and independently authenticate the measurement/certificate sources;
7. separate ticket popularity (distribution of purchases) from the physical draw distribution;
8. preregister any physical model and keep a prospective holdout; evaluate 4/5 and 5/5 separately against the exact 1/98,280 single-line null.

## 5. Submission notes

- Preferred route: Plataforma Nacional de Transparencia, entity Lotería Nacional. The request text is intentionally detailed but asks for existing records rather than access credentials or new analyses.
- Also route the custody portion to the OIC through the institution's internal referral. Do not assume that the OIC is a separate PNT subject without verifying the applicable directory.
- No request has been submitted. This document is a ready-to-use package for authorization and filing.
- Do not state that the project has acquired raw participation files, per-contest weights, machine IDs or provider successor identity until those records are actually delivered and verified.
- Keep PRs in draft and do not merge without authorization.

## 6. Existing PR sources in the repository

- V329/V330: operational sales files and historical migration.
- V331: institutional record-owner routing and anonymized selection data request.
- V332: sales cubes, daily SICAL interfaces and financial reconciliation.
- V333: CA-01 to CA-08 monitoring logs.
- V334: Article 9 pre-draw complete participation file and OIC safe custody.
- V335: corrected SGVO-PRO-05 revision 39 participation/physical provenance package.
- V336: SICAL provider continuity and operating manual status.
- V337: SGVO-MAN-02 equipment manual status and per-draw evidence.

## 7. Status and non-interference

- Documentation only. No code changed and no tests claimed.
- No original participation files, electronic signatures, OIC media, actual weight strips, scale certificates, per-draw equipment IDs, videos or successor contract acquired.
- No PNT/OIC request submitted.
- No predictive edge claimed.
- No changes to main, canonical history or V294. No PR merged.
## 8. Confirmed institutional custody and maintenance owners (2026 organization manual)

The February 2026 Lotería Nacional General Organization Manual (SAF-MAN-12, public) gives a stronger records-owner map than a generic request to IT:

- **Subgerencia de Operación de Concursos, Juegos y Sorteos Electrónicos e Instantáneos** (SAF-MAN-12 §3.2.3.1, printed p. 146): among its express functions are administering creation, custody and archiving of documents produced during electronic/instant draws, including acts, video recordings and operational records; and providing original records under its custody to support certifications.
- **Gerencia de Operación de Concursos, Juegos y Sorteos** (SAF-MAN-12 §3.2.3, printed p. 144): supervises the annual preventive/corrective maintenance calendar for draw machinery and the electronic draw set.
- **Dirección de Recursos Materiales y Servicios Generales**: SGVO-PRO-05 revision 39 policy 26 assigns preventive/corrective maintenance of the physical draw set according to the annual calendar prepared by the responsible electronic-draw Subgerencia.
- **Subgerencia de Operación de Concursos, Juegos y Sorteos Electrónicos e Instantáneos**: SGVO-PRO-05 revision 39 policies 24–25 assign preparation of the annual draw-equipment maintenance calendar and annual scale calibration schedule; calibration frequency may change if draw volume increases significantly.
- **Dirección de Tecnologías de la Información y Telecomunicaciones / Control de Datos / Centro de Monitoreo**: electronic participation/cancellation files, signatures, interfaces, SICAL logs, CA records and database/cube copies.
- **OIC**: custody of the sealed participation-file media and records formally transferred under the applicable procedure.

Official 2026 General Organization Manual:
https://www.loterianacional.gob.mx/Documentos/Manual_de_Organizacion_General_de_Loteria_Nacional.pdf

### Required routing sentence for Request A

Add the following paragraph to section H of the Spanish request:

“De manera específica, solicito que la búsqueda de actas, anexos, videograbaciones y registros operativos se realice en la Subgerencia de Operación de Concursos, Juegos y Sorteos Electrónicos e Instantáneos, que conforme al Manual de Organización General de febrero de 2026 tiene funciones expresas de elaboración, custodia y archivo de esa documentación y de facilitar los originales para certificación. Para mantenimiento y calibración, solicito búsqueda también en la Gerencia de Operación de Concursos, Juegos y Sorteos, la Dirección de Recursos Materiales y Servicios Generales y la propia Subgerencia responsable del calendario anual. Para cada clase documental, identifíquese el área que mantiene el original, la copia de consulta y la versión certificada.”

### Update to request section H

Add the Subgerencia de Operación de Concursos, Juegos y Sorteos Electrónicos e Instantáneos, Gerencia de Operación de Concursos, Juegos y Sorteos and Dirección de Recursos Materiales y Servicios Generales to the explicit area list. Do not assume that Technology is the custodian of the Acta or original video when the 2026 organization manual assigns custody/archiving functions to the draw-operations Subgerencia.

### Practical consequence

Request the original/certified record package from the documentary custodian, not just an export from the vendor: complete Acta, CS-11, signed weight strip, original video, edit/copy linkage, CS-02, CS-12 and operational incident records. This also creates a documented route to certify missing or incomplete records. The organizational manual establishes assigned functions, not that every file in the 2019–2026 scope is present or complete.