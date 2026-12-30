# V332 — Cubes de ventas and SICAL internal evidence trail (2026-12-30)

## Executive finding

A stronger route to Chispazo's operational sales records is now documented in Lotería Nacional's own current Normateca, not merely in the 2024 vendor procurement.

The current "Normas Sustantivas Vigentes" index lists:
- SGAF-PRO-46, "Procedimiento para la actualización de información de los cubos de ventas", last updated 23-Mar-2026.
- SGAF-INT-48, "Instructivo del Servicio Integral de Captación de Apuestas en Línea (SICAL)", last updated 27-Mar-2026.
- SGAF-PRO-88, "Procedimiento atención a solicitudes de base de datos, altas bajas y/o modificaciones", last updated 27-Mar-2026.

Official index:
https://comercializadores.loterianacional.gob.mx/Normateca/Sustantivas?id=2

The index lists these as current substantive standards. SGAF-INT-48's revision history explicitly records revision 08 in March 2026 to align the SICAL instruction with the authorized organizational structure and the 2-Jan-2026 amendment to the Organic Statute. This is a valuable continuity signal but not proof by itself that the 2024 IGT contract was extended or that IGT remains the operator after 30-Sep-2026.

## Evidence read from the official scanned procedures

### 1. SGAF-PRO-46 — update of sales cubes

Official PDF:
https://comercializadores.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgaf_pro_46.pdf

The Normateca index says its latest update was 23-Mar-2026. The scanned document is a 16-page public procedure, key page references below refer to its printed page numbers.

- Printed page 1: key SGAF-PRO-46, public; publication stamp 23-Mar-2026.
- Printed page 3: objective is to keep sales-cube information equal to information presented by the provider's Integral Online Wager Capture Service (PSICAL/SICAL), so there is no difference in received information. When differences exist at sales close, tasks are run to reprocess the information through Systems.
- Printed pages 4–5: the procedure names the sales files used by the daily cube workflow:
  `daily_sales.txt`, `instant_daily_sales.txt`, `agent_location.txt`, `device_location.txt`, and `instant_products.txt`.
  It says the files carry previous-day sales and agent/commercializer information used to update the sales cube. It describes loading into work tables and subsequent processing/aggregation.
- Printed pages 4–5: named legacy automation and database objects include `DTS_Archivos_Sybase_Agentes`, `Proceso_Diario_Cubo_Ventas_Siscal`, `ProcesaCuboGems`, and `ValidarCubos`; server references include DSS01/DSS02-B and directories such as `L:\Cubos` and `L:\Cubos_DSS01`.
- Printed pages 6–9: the control procedure requires comparisons of net sales in the New Sales Cube, Sales Cube (Records), and Gems Sales Cube against the SICAL sales close. It documents escalation to Systems, correction/reprocessing and re-validation when discrepancies occur. The recorded evidence includes the cube reports, e-mail notices and user-created macro execution logs.

Important qualification: these paths, task names, server identifiers and timings are the contents of an internal procedure that originated in 2010 and whose public index records a 2026 update. They are precise search keys for current and historical records, but should not be assumed to be live server names or unchanged production architecture in December 2026. The request asks for current equivalents and the effective version history.

### 2. SGAF-INT-48 — SICAL operating instruction

Official PDF:
https://comercializadores.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgaf_int_48.pdf

The Normateca index says last update 27-Mar-2026. Printed page 8 records revision 08, March 2026, explicitly to align the instruction with the authorized organization and the amended Organic Statute of 2-Jan-2026.

- Printed page 3: objective and scope say the Subgerencia de Operación de Sistemas de Sorteos Electrónicos and the Departamento de Desarrollo de Sorteos Electrónicos consult SICAL server information and execute the administrative processes required by Lotería Nacional.
- Printed pages 3–4: after automatic sales closure, Department of Electronic Draw Development integrates the active contest/draw files into Lotería Nacional servers, processes sales files in the production server, and verifies the information against the SICAL daily sales report.
- Printed page 4: the instruction says the sales files and their MD5 signatures are copied from production to a contingency server, where sales are loaded and verified and winner selection is performed. It sets different operational timing for intraday draws and the 21:00 draw. This establishes an internal contingency-copy/integrity-validation process, not independent public custody certification.
- Printed page 4: the instruction says prize-payment files for active products are integrated daily to Lotería Nacional servers and verified for updating the prize-payment system.
- Printed page 4: the SICAL sales files `daily_sales.txt` and `instant_daily_sales.txt` feed the New Sales Cube, Sales Cube (Records), and Gems Sales Cube.
- Printed page 4–5: the SICAL instruction explicitly identifies the Jefatura del Departamento de Desarrollo de Sorteos Electrónicos and the Jefatura del Departamento de Centro de Monitoreo, within the Subgerencia de Operación de Sistemas de Sorteos Electrónicos, as operational owners. It describes SICAL user administration (STO-18 forms), incident reporting and periodic review of active users.
- Printed page 8: revision 08 is dated March 2026 and states the instruction was updated to match the authorized structure after the 2-Jan-2026 Organic Statute change.

This procedure demonstrates a defined agency-side receipt, verification, contingency-copy and prize-file process. It does not prove the copies exist for every draw from 2019–2026, have not been overwritten, or have remained complete after a vendor transition. Seek manifests, actual file samples, signatures, logs and retention/backup evidence.

### 3. SGAF-PRO-88 — database request and custody workflow

Official PDF:
https://comercializadores.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgaf_pro_88.pdf

The Normateca index says last update 27-Mar-2026. Printed page 1 shows procedure SGAF-PRO-88, public, issued February 2020; the publication stamp on the current copy is 27-Mar-2026.

- Printed page 3: the procedure's scope includes IT/Telecommunications, Systems, Data Center, Database Submanagement, and all administrative units in their roles as requesters and information custodians.
- Printed page 4: it assigns formal routing through the Directorate of IT and Telecommunications, Systems Management and Operation and Technology. It says custodians of information in administrative units are responsible for the request and identifies the Gerencia de Sistemas Sustantivos as a validating/authorizing route for access privileges.
- Printed pages 5–6: the workflow calls for an official request authorized at least at Gerente level; Systems receives and reviews it, routes the database/application request to Operation and Technology and Database Submanagement; the request is documented, executed, and archived with notification back to the requesting unit.

Qualification: SGAF-PRO-88 governs internal access provisioning and database/application requests, not public information requests. We use it to identify the institutional data-owner/technical workflow and request existing exports, schemas and custodian records through transparency. We are not requesting privileged user accounts or direct access to production systems.

## What this changes in the evidence strategy

Previous requests focused heavily on the SICAL provider and daily source files. The internal procedures show a second copy-and-derive chain maintained within Lotería Nacional:

SICAL production source → daily sales files / MD5 → agency production/contingency servers → Sales Cubes (New / Records / Gems) → daily and weekly reconciliation/reprocessing records.

This provides multiple possible records even if the original provider has changed:
1. Source files received from SICAL and their MD5 sidecars.
2. Contingency copies and integrity checks.
3. Current and historical cube outputs.
4. Cube staging tables and exportable aggregate records.
5. Sales close reports and reconciliation artifacts.
6. E-mails, incident reports, reprocessing logs and quality-plan records.
7. Current equivalent system paths, migration manifests and archive inventories.

The sales cubes are not established as containing the exact five-number selection purchased on each line. They are a promising route to product/modality/daily sales denominators and channel/agent/device dimensions. Exact combination popularity must remain a separate requested field/table and may not exist in the cubes.

## Targeted PNT addendum — exact request text

Add this block to the V331 draft request, citing SGAF-PRO-46, SGAF-INT-48 and SGAF-PRO-88 by their internal keys and public links:

**E. Cubos de ventas, archivos diarios y conciliación SICAL**

17. Solicito copia electrónica, en su formato nativo o exportación reutilizable, de los archivos diarios y sus diccionarios/layouts identificados en los procedimientos vigentes SGAF-PRO-46 y SGAF-INT-48: `daily_sales.txt`, `instant_daily_sales.txt`, `agent_location.txt`, `device_location.txt` e `instant_products.txt`, o sus equivalentes actuales, para Chispazo Clásico y Chispazo de las Tres, periodo 2019-01-01 a 2026-12-30. Si los archivos contienen todos los productos, solicito el campo que identifica el producto y la modalidad y la versión íntegra del layout.

18. Solicito las extracciones o reportes existentes del Cubo de Ventas Nuevo, Cubo de Ventas (Registros) y Cubo de Ventas Gems que correspondan a Chispazo, desglosados al máximo nivel ya almacenado por fecha de operación, fecha/concurso, modalidad, canal, agente/comercializador, terminal/dispositivo, ventas brutas, cancelaciones, ventas netas y número de participaciones o transacciones, con diccionario, unidad de conteo y reglas de agregación. Si esos cubos no conservan detalle a nivel de concurso/modalidad, solicito que se indique expresamente el menor nivel de granularidad disponible.

19. Solicito los reportes diarios de cierre de ventas SICAL contra los cuales, conforme a SGAF-PRO-46, se comparan los cubos, y los resultados de las validaciones de Cubo Nuevo, Cubo de Ventas (Registros) y Cubo Gems. Inclúyanse diferencias detectadas, productos incompletos/erróneos, correos de notificación, tickets de incidente, bitácoras de reproceso, ejecuciones de las tareas equivalentes a `Proceso_Diario_Cubo_Ventas_Siscal` y `ValidarCubos`, y actas o constancias de cierre/aceptación existentes.

20. Solicito los archivos de ventas y sus firmas MD5 que, conforme a SGAF-INT-48, se integraban a servidores institucionales y al servidor de contingencia para verificar ventas y seleccionar ganadores; así como inventarios, bitácoras de copia, acuses, manifiestos, resultados de validación de firmas y evidencia de respaldo/restauración. La petición incluye los archivos equivalentes actuales si cambió la arquitectura o la nomenclatura.

21. Solicito inventario de los servidores, repositorios, bases de datos, tablas, cubos y ubicaciones documentales —históricas y vigentes— donde se recibieron, copiaron, procesaron o conservaron los archivos y cubos descritos. Respecto de los nombres históricos citados en SGAF-PRO-46 (DSS01, DSS02-B, `L:\Cubos`, `L:\Cubos_DSS01`, `dss10_cubos`, `dss02-b_local`), solicito que se informe si siguen vigentes o cuáles son sus equivalentes, sin requerir credenciales ni datos que comprometan la seguridad institucional.

22. Solicito versiones anteriores y vigentes de SGAF-PRO-46, SGAF-INT-48 y SGAF-PRO-88, control de cambios, documentos fuente editables, planes de calidad, catálogos y layouts; así como las áreas y cargos que actualmente responden por recepción, validación, conciliación, administración de bases/cubos y custodia/archivo de la información.

23. Conforme a SGAF-PRO-88, solicito que se identifique la unidad custodiante de cada base/cubo y el área técnica que atiende los requerimientos de extracción. No solicito alta de usuario, contraseñas, acceso a sistemas productivos ni privilegios. Solicito únicamente copias o exportaciones de información existente y versiones públicas disociadas.

**F. Selección numérica adquirida: pregunta separada**

24. Los procedimientos de cubos consultados describen ventas agregadas, pero no demuestran que los cubos conserven las selecciones numéricas de cada participación. Por separado, solicito se informe si el detalle de ventas de SICAL, su archivo de tickets o alguna tabla histórica contiene la selección numérica efectivamente adquirida en cada participación de Chispazo. Si existe, solicito copia anonimizada o tabla agregada por concurso, modalidad y combinación de cinco números con conteo de participaciones, sin datos personales. Si no existe o no se conserva, solicito respuesta expresa indicando sistema, tabla/archivo consultado, periodo disponible, unidad responsable y política de retención.

## Analysis gates

- Treat Sales Cubes as denominator/reconciliation/channel sources only after schema and data dictionary arrive.
- Never infer individual line count from ticket count until multijugada, múltiple, cancelaciones, devoluciones, free/promotional entries and aggregation are defined.
- The exact five-number selections sales distribution is a distinct dataset. Absence from the published procedure does not prove it is absent from SICAL; it requires a separate targeted query.
- Keep purchased-combination popularity separate from physical draw fairness. Player choice concentration cannot itself predict the machine outcome.
- No prospective or retrospective edge claim until source custody, hashes, complete population, modality, contest identity, time, and analysis protocol are independently verified.

## Current status and boundaries

- New primary-source procedure evidence identified and inspected from the official Normateca index and linked PDFs.
- The public index reports current status and update dates; the underlying files are scanned documents whose contents have been visually inspected.
- No original SICAL data, cube export, exact selected-line ledger or sales denominators obtained.
- No PNT request submitted.
- No provider after 30-Sep-2026 independently identified. March 2026 procedure revision is not evidence of a post-September contract.
- Documentation only; no software tests claimed.
- No changes to `main`, canonical history or V294; no merge.


## 4. SGAF-PRO-25 — revenue transaction and accounting trail

Official Normateca index:
https://comercializadores.loterianacional.gob.mx/Normateca/Sustantivas?id=2

Official PDF:
https://comercializadores.loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgaf-pro-25.pdf

The current substantive-standards index lists "Procedimiento de ingresos por venta de quinielas" (SGAF-PRO-25), issued 01-Dec-2004 and updated 23-Mar-2026. The scanned public copy has revision level 13 and a publication stamp of 23-Mar-2026.

Key visual inspection findings:
- Printed page 3: scope covers Gerencia de Crédito y Cobranza, Subgerencia de Liberación and the Jefatura del Departamento de Lotería Electrónica. Its stated purpose includes recording revenue from sales, commissions and prizes paid by commercializers/agencies, plus recovery of their settlements.
- Printed page 4: Gerencia de Crédito y Cobranza receives electronically transmitted TXT files containing sales transactions, commissions and paid prizes; it also receives signed product-balance listings and creates an electronic "Balance General" on the intranet as support for accounting entries.
- Printed pages 4–5: Departamento de Lotería Electrónica reviews sales, commissions and prize-payment registrations in SILNI, validates/approves the figures, and sends the corresponding accounting entries to GRP.
- Printed page 6: the procedure describes daily and weekly accounting records for sales transactions, commercializer/agent balances, commissions and prize payments, with supporting vouchers.
- Printed pages 7–10: the workflow includes bank deposit and liquidation records, reconciliation of the SILNI total against bank statements, weekly closure and supporting records; the close process calls for monthly account statements and summaries of commercializers/agencies.

This offers a financial-control path independent from the daily SICAL sales files and sales cubes. It does not establish that an accounting TXT or balance contains purchased number selections. Treat it as a sales denominator / accounting reconciliation source unless the data dictionary proves more detail.

### Targeted PNT addition — transaction and accounting trail

Add to the V331 request:

**G. Archivos de transacciones, balances por producto y registros contables (SGAF-PRO-25)**

25. Solicito los archivos electrónicos TXT que, conforme a SGAF-PRO-25, contienen las transacciones de ventas, comisiones y premios pagados por producto, canal y/o comercializador/agente; así como sus layouts, diccionarios, catálogos, reglas de validación, fechas de corte y definiciones de unidad de registro. Inclúyanse los archivos de transacciones semanales, sus versiones diarias cuando existan y sus equivalentes actuales para el periodo 2019-01-01 a 2026-12-30, identificando Chispazo Clásico y Chispazo de las Tres.

26. Solicito los listados firmados de balance de ventas y comisiones por producto y los listados de premios pagados que sirven de soporte al archivo electrónico "Balance General"; además de los archivos de balance general, pólizas, soportes contables, registros diarios/semanales, estados de cuenta y concentrados mensuales mencionados en SGAF-PRO-25, en versión pública y con los datos personales o bancarios protegidos disociados.

27. Solicito las evidencias de validación/aprobación de cifras en SILNI por el Departamento de Lotería Electrónica, envíos a GRP, conciliación del saldo SILNI contra estados de cuenta bancarios, diferencias, correcciones, ajustes, pólizas complementarias y constancias de cierre semanal/mensual, desglosadas por producto y modalidad cuando el sistema genere ese desglose.

28. Solicito que cada exportación o reporte identifique expresamente el importe bruto de ventas, cancelaciones/devoluciones, comisiones, premios pagados, liquidación neta, número de transacciones y número de participaciones, si estos últimos campos existen. No equiparar transacción, boleto, participación y combinación; proporcionar las definiciones y factores de conversión que obren en los sistemas.

29. Para selección numérica comprada, solicito que el área técnica confirme por separado si el TXT transaccional, la fuente SICAL, una tabla operativa u otro repositorio conserva las cinco cifras seleccionadas por participación de Chispazo. En caso afirmativo, solicitar extracción anonimizada o tabla agregada por concurso, modalidad y combinación de cinco números. En caso negativo, indicar cuáles layouts, tablas y repositorios se revisaron, los periodos disponibles y la política de retención aplicable.

### Financial source reconciliation gates

- Match source sales-close totals and cube totals to SILNI validated figures, TXT transaction totals, signed per-product balances and posted GRP journal amounts.
- Preserve the distinction between gross sales, cancellations, commissions, prizes paid, deposits, net settlement and recognized accounting revenue.
- Verify whether reports are by sale date, settlement date, accounting date, product, modality or retailer.
- Verify if cashless/electronic sales, physical terminal sales, B2B sales, free/promotional play and reversals are included or excluded.
- Never infer ticket count, line count or combination count from revenue alone without the rate and multi-play mapping.
- Financial records can validate denominators and accounting totals; they do not by themselves identify the combination selected on a purchased line.

## Revised practical acquisition order

Ask the institution to produce in this order:
1. Existing annual/monthly exports from Sales Cubes (New, Records, Gems), split by Chispazo modality.
2. Daily SICAL source files and MD5/integrity logs.
3. TXT transaction files, product balance lists and prize-paid summaries under SGAF-PRO-25.
4. SILNI validated figures and GRP accounting journals, plus bank reconciliations.
5. Exact five-number selection-level purchase data as a separate technical question, with anonymized/agregated alternative.
6. If no historical export exists, request the custodian's written search report identifying repositories, systems, date ranges, retention/backup status, migration evidence and responsible areas.

## New evidence update

The request is no longer dependent only on contractor delivery. At least three current Normateca procedures describe an internal agency-side record trail:
- SGAF-INT-48: SICAL server files, MD5, agency production/contingency copies, draw processing and prize files.
- SGAF-PRO-46: daily sales input files, New/Records/Gems cubes, validation and reprocessing.
- SGAF-PRO-25: sales/commission/prize TXT files, signed per-product balances, SILNI validation, GRP accounting and bank reconciliation.

The key unknowns remain actual file availability for each draw, the exact schemas and selection-level granularity, completeness since 2019, and the post-30-Sep-2026 operator/custodian.
