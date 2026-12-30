# V333 — SICAL Monitoring Controls and Operational Log Acquisition (2026-12-30)

## Executive finding

The strongest new evidence is Lotería Nacional's SGAF-PRO-47, "Procedimiento Monitoreo de Sistemas del Servicio Integral de Captación de Apuestas en Línea", published as current on **15-Dec-2026** by the Dirección de Tecnologías de la Información y Telecomunicaciones. The document's cover records approval at the Fourth Ordinary Session of the Internal Regulatory Improvement Committee on 15-Dec-2026, version 01.

Official Normateca index:
https://comercializadores.loterianacional.gob.mx/Normateca/Sustantivas?id=2

Official document:
https://comercializadores.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgaf_pro_47.pdf

This is an important continuity fact: the agency had a newly published, current internal procedure for monitoring SICAL systems after the 30-Sep-2026 end date previously identified for contract C-2024-00134979. It establishes agency-side SICAL monitoring duties and required record types in December 2026. **It does not identify the post-30-Sep-2026 provider or prove that the same 2024 vendor contract was extended.** It must not be used to infer that IGT remained the provider.

## Exact controls and records in SGAF-PRO-47

Visually inspected document pages (PDF page indexing begins at 0; printed pages indicated below):

1. **Cover / publication metadata (PDF page 0):** procedure title, key SGAF-PRO-47; publication date 15-Dec-2026; version 01; responsible area Dirección de Tecnologías de la Información y Telecomunicaciones; approval at Fourth Ordinary Session of the Internal Regulatory Improvement Committee on 15-Dec-2026.

2. **Objective and scope (printed p. 3 / PDF page 3):** supervise the operation of online wagering capture systems (communications, products, etc.), corrective maintenance for physical terminals and timely/correct receipt of interfaces, to identify/register/report incidents affecting total or partial wager capture and transaction integrity. The process begins when monitoring staff identify an incident in the primary system and notify the IT/Telecommunications Directorate.

3. **Monitoring tools (printed p. 4 / PDF page 4):**
   - SICAL application: real-time record of sales transactions, cancellations and validations; used to verify primary system operation.
   - System-monitoring tool: real-time status of primary, secondary and alternate systems, overall and per product.
   - Network-monitoring tool: real-time status UP/DOWN/DISCONNECTED between primary system and physical terminals.
   - Contact-centre reports and physical terminals are also used for corrective-maintenance monitoring.

4. **Incident classes (printed p. 5 / PDF page 5):**
   - Primary-system failures causing partial loss of sales within tolerance.
   - Interface files with incorrect data or delivered outside tolerance.
   - Primary-system inoperability causing lost sales with no tolerance for resolution.
   - Delayed corrective maintenance for physical terminals.
   The procedure calls for CA-07 control of risks and CA-08 root-cause analysis/follow-up for relevant control weaknesses. Incident documentation is retained in CA-04.

5. **Daily monitoring / sales record (printed p. 9 / PDF page 9):**
   - Every day 08:00–21:00, monitoring staff verify SICAL real-time registration of sales transactions, cancellations and payments.
   - It requires an electronic **CA-01 "Registro Diario de Ventas"**, with hourly records.
   - It requires supervision of active products in primary, secondary and alternate systems and the electronic **CA-03 "Actividad de los Sistemas"**, also hourly.
   - Network communications between terminals and primary system are checked every half hour 08:00–21:00 and logged in **CA-02 "Registro Diario de Comunicaciones"**.
   - It requires review of the prior month's incidents during the first seven business days of each month.

6. **Interface monitoring (printed pp. 11–13 / PDF pages 10–12):**
   - The Centro de Monitoreo daily supervises interface delivery using SILNI to determine whether files reached Lotería Nacional servers within the permitted time.
   - Listed interface artifacts include files for non-issued tickets in electronic products and other products, technical communication files, MJFs, system logs and ticket-authentication files for Lotería Nacional TPV and alternate commercializer terminals.
   - For incorrect or late interfaces, the process requests correction and retransmission by e-mail, records the case in **CA-06 "Informe de Interfaces"**, and routes it for review/validation.
   - Evidence/registrations include SILNI, e-mail, daily sales and communications records, interface reports and incident bitácoras.

7. **Incident close-out (printed p. 14 / PDF page 13):** the IT/Telecommunications Director receives formal notifications and records including CA-04 system incidents, CA-05 corrective terminal maintenance and CA-06 interface reports, with supporting CDs/attachments where applicable.

8. **Quality plan (printed p. 16 / PDF page 15):** daily verification that test terminals issue required active-product test tickets; test tickets must be cancelled. This points to a further quality-control record to request, but should not be conflated with customer transactions.

## New route to establish actual operations after 30-Sep-2026

The December 2026 procedure is the first strong current institutional operational record located after the contract term. It creates a focused follow-up that does not require guessing which contractor succeeded IGT.

Request directly from Lotería Nacional:
- The current and historical versions of SGAF-PRO-47 and its approval/change-control records.
- The **15-Dec-2026** approval record and any committee minute, implementation notice or internal distribution record.
- CA-01, CA-02, CA-03, CA-04, CA-06 and applicable CA-07/CA-08 logs/reports for both Chispazo modalities, 2019–2026, with fields, timestamps, product IDs and retention rules.
- The SICAL application and system-monitoring products' daily/hourly output, including primary/secondary/alternate system uptime and product-active state.
- Interface receipt timestamps, file names, source/destination systems, data-quality status, correction/retransmission e-mails and late/malformed interface incidents.
- Monthly incident summaries and first-seven-business-day reviews; corrective actions, root-cause analyses and closure records.
- The system names, versions, suppliers, service-level owners, operators, administrators and support contacts in effect on 30-Sep-2026, 1-Oct-2026 and 15-Dec-2026.
- Any service continuity, bridge, extension, new contract, transfer/acceptance, handover, asset return, migration, contingency or supplier transition instrument that supports operations from 1-Oct-2026 forward.
- Any contract number, purchase order, award or direct award that covers SICAL operations, support, monitoring, hosting, network, interfaces or maintenance after 30-Sep-2026. Request the scope and technical annex, not merely the contract title.

## Exact targeted PNT addition (Spanish)

**H. Monitoreo institucional SICAL y registros CA-01 a CA-08 (SGAF-PRO-47, vigente desde 15-12-2026)**

30. Conforme al procedimiento público SGAF-PRO-47, publicado el 15 de diciembre de 2026, solicito versión pública íntegra del procedimiento, sus versiones anteriores, historial de cambios, acta o minuta de aprobación de la Cuarta Sesión Ordinaria del Comité de Mejora Regulatoria Interna de 15-12-2026, constancias de entrada en vigor, difusión e implementación, así como los responsables actuales por cargo y unidad administrativa.

31. Solicito los registros electrónicos CA-01 "Registro Diario de Ventas", CA-02 "Registro Diario de Comunicaciones", CA-03 "Actividad de los Sistemas", CA-04 "Incidencias del Sistema", CA-05 "Mantenimientos Correctivos a las Terminales" y CA-06 "Informe de Interfaces", así como los formatos CA-07 "Control de Riesgos" y CA-08 "Análisis de Causa Raíz y Seguimiento", o sus equivalentes actuales. Alcance: 2019-01-01 a 2026-12-30, específicamente Chispazo Clásico y Chispazo de las Tres. Si los formatos son mult producto, solicito el campo/clave que permite identificar producto y modalidad. Si el periodo de conservación de cada registro es menor, solicito su periodo real de disponibilidad y el instrumento archivístico aplicable.

32. Para CA-01 solicito los valores y marcas temporales registrados por hora, entre 08:00 y 21:00, respecto de transacciones de venta, cancelaciones y pagos, incluyendo identificación del producto, modalidad, concurso cuando exista, totales, estado de procesamiento y correcciones. Solicito también el layout, catálogo y definición de unidad de registro.

33. Para CA-02 y CA-03 solicito los estados históricos UP/DOWN/DISCONNECTED y el estado de disponibilidad de sistemas primario, secundario y alterno, por producto y franja horaria, junto con reportes de monitoreo, registros de alerta, interrupciones, restablecimientos, cambios de estado y ventanas de mantenimiento. No solicito credenciales, topología sensible ni detalles que comprometan la seguridad; puede entregarse versión pública agregada por hora/día/producto.

34. Para CA-04, CA-06 y sus bitácoras solicito fecha/hora de detección, tipo de incidencia, producto/modalidad afectada, alcance, pérdida parcial/total de captura si fue registrada, interfaz o archivo afectado, notificación, solicitud de corrección/retransmisión, entrega corregida, validación, causa raíz, acción correctiva y fecha de cierre. Inclúyanse los registros de interfaces incorrectas o fuera de tolerancia y sus correos de notificación, con datos personales protegidos disociados.

35. Solicito los informes mensuales de incidentes que el procedimiento manda revisar durante los primeros siete días hábiles de cada mes, los planes de calidad, reportes de cumplimiento, indicadores de disponibilidad y tiempos de atención, informes de mantenimiento correctivo y documentos de seguimiento de riesgos/causas raíz.

36. Solicito identificar los sistemas, aplicaciones, versiones, empresas proveedoras/operadoras, administradores y contratos que dieron soporte a SICAL en estas fechas de corte: 30-09-2026, 01-10-2026 y 15-12-2026. Para cada cambio, solicito contrato, convenio modificatorio/prórroga, adjudicación, orden de servicio, acta de entrega-recepción, plan de transición, continuidad, aceptación, migración o documento que acredite el título jurídico y técnico del operador. Si no hubo cambio, solicito identificar el instrumento vigente que sustentó la operación.

37. Solicito que la búsqueda incluya los repositorios del Centro de Monitoreo, SILNI, Dirección de Tecnologías de la Información y Telecomunicaciones, Subgerencia de Operación de Sistemas de Sorteos Electrónicos, Gerencia de Operación y Tecnología, Departamento de Desarrollo de Sorteos Electrónicos, responsables de CA-01 a CA-08, unidades de contratación y administración del contrato, y Coordinación de Archivos. Para cada unidad, solicito resultado de búsqueda, repositorios consultados, periodos disponibles y causa documentada de cualquier faltante.

## Scope boundary: SGVO-PRO-72 and SGVO-PRO-73

The current Normateca also lists SGVO-PRO-72 (follow-up of sales of Lotería Nacional draws) and SGVO-PRO-73 (sales analysis of Lotería Nacional draws), both stamped 27-Mar-2026. However, the inspected copies assign these processes to Gerencia de Ventas de Lotería Tradicional and require approval/reporting through that unit. They cover official SIL statistics, accumulated sales, prize payments/refunds/commissions, and comparative sales analysis, but the documents as inspected do **not** establish that their reports include Chispazo Clásico / De las Tres. Do not treat them as a Chispazo-specific primary data source without product-scope confirmation. Request only any SIL/Cubo data already cross-product that explicitly includes Chispazo and its product identifiers.

## What this does and does not establish

Established by the 15-Dec-2026 SGAF-PRO-47 procedure:
- Lotería Nacional had a current, formally approved internal procedure for SICAL monitoring after 30-Sep-2026.
- It prescribed daily monitoring of SICAL sales, cancellations, payments, product activity, primary/secondary/alternate system states, and network status.
- It prescribed hourly, half-hourly, monthly and incident/interface record types with named forms CA-01 through CA-08.
- It identifies institutional repositories/systems and responsible groups to search, including Centro de Monitoreo, SILNI and IT/Telecommunications.

Not established:
- Which vendor/operator supplied SICAL on 1-Oct-2026 or 15-Dec-2026.
- Whether the monitoring controls were actually executed on every day, whether the logs are complete, or whether older records survive.
- Whether CA-01 contains the exact five selected numbers for each paid participation.
- Whether any monitoring anomaly correlates with winning outcomes or creates predictive advantage.

## Acceptance and research gates

- Obtain native originals/exports with source, acquisition date/time, media type, hashes, custodian and exact scope.
- Reconcile CA-01 hourly transaction totals to SICAL source files, daily cubes, SILNI transaction data, signed balance records and GRP accounting.
- Match CA-06 receipt/validation times to source file and MD5 manifests; retain re-transmission/correction versions instead of overwriting.
- Verify CA-02/CA-03 timestamps and time zone, daylight/time changes, sampling frequency, gaps and monitoring-system retention.
- Treat missing incident records as missingness, never as proof no incident occurred.
- Separate sales data, system-availability data, and physical draw outcomes. No edge claims without independent prospective protocol.

## Current status and limits

- SGAF-PRO-47 is an official public procedure bearing 15-Dec-2026 publication/approval metadata; pages inspected visually.
- SGVO-PRO-72/73 were inspected and scoped to the Traditional Lottery sales workflow, not accepted as direct Chispazo evidence.
- No SICAL logs, CA records, historical sales files, provider identity or post-2026 service contract has been obtained.
- No PNT request has been submitted.
- Documentation only; no software tests claimed.
- No changes to `main`, canonical history, V294 or previous PRs; no merge.
