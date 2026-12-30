# V329 — Operational sales-record evidence and targeted information request

**Observation date:** 2026-12-30  
**Status:** FIRST-PARTY TECHNICAL SPECIFICATION LOCATED; HISTORICAL TRANSACTION FILES NOT ACQUIRED  
**Classification:** DATA-ACCESS PATH IDENTIFIED — NO SALES DATA OR TICKET-LEVEL SELECTION DATA ACQUIRED

## 1. High-value source finding

Lotería Nacional's 2021 international procurement specification for the “Servicio Integral para Captación de Apuestas en Línea” (LA-006HJY001-E177-2021) documents operational interfaces for the sales-capture system.

The specification says:
- Daily files contain sales and cancellations for products and their modalities, with header, detail and totals sections, ASCII comma-separated format.
- The currently listed product modalities explicitly include “Chispazo de las Tres” and “Chispazo Clásico”.
- Separate daily “tickets” files contain information exclusively about all winners, prize amounts and the draw; “centinelas” files contain the total number of records in the tickets file.
- A management interface for draw information includes product name, draw number/date, gross sales, cancellations and net sales, as well as winning numbers, winner mask, prize divisions, total winners and prizes.
- The same specification describes historical consultation of contests/draws up to six years in that system.

Primary source:
https://loterianacional.gob.mx/Documentos/Legal/AdqLic/LA-006HJY001-E177-2021.PDF

Relevant PDF pages:
- Page 164: daily sales/cancellations files, format and product/modality list.
- Page 165: tickets and centinelas files and their definitions.
- Page 186: draw-level sales, cancellations, net sales, contest identifier/date and prize results; historical query horizon up to six years.
- Pages 185–186: real-time sales by product, with bets, cancellations, validations, complaints, discounts and other operational fields.

**Important limitation:** this is a 2021 procurement/technical specification. It documents requirements for the contracted system, not proof that the same interfaces remain deployed unchanged in 2026, nor proof that the underlying files are public or retrievable by the public. No raw operational file, schema sample or current system export has been acquired.

## 2. What the source does and does not establish

Established by the specification:
- The operational data model distinguished Chispazo Clásico and Chispazo De las Tres.
- The specified system supported daily sales/cancellation files by product and modality.
- The specified draw-information interface included gross sales, cancellations and net sales by draw.
- Winner-ticket records and the count of records in the winner file were separate interfaces.

Not established:
- That a historical per-draw file exists for every contest from 2019–2026.
- That Lotería Nacional still retains the same data or uses the same vendor/system.
- The exact field names, code lists, schema version or whether quantities mean receipts, bets, combinations, simple-line equivalents or another unit.
- That the winner “tickets” file contains losing tickets or player selections. The specification says it contains winners only.
- That the centinelas count is a count of all tickets sold. It is a count of records in the winners file.
- That the files expose the individual five-number combinations selected by players.

## 3. Minimum fields to request

Request existing records in native electronic format, by draw and modality, without asking Lotería Nacional to create a new analysis:

### A. Sales and cancellations
1. Product name and stable product/modality code.
2. Contest/draw number, draw date and sales-close timestamp.
3. Gross sales amount and currency.
4. Number/count of sales transactions and bets.
5. Number/count of tickets/receipts, if maintained as a separate unit.
6. Number/count of combinations or participation units, if maintained.
7. Cancellations, refunds, discounts, free entries and adjustments as separate counts and amounts.
8. Net sales after cancellations/adjustments.
9. Header/detail/totals layout, field dictionary, code lists and schema/version history.

### B. Multiple plays and unit reconciliation
10. The operational definition of “apuesta”, “participación”, “boleto”, “combinación”, “línea sencilla” and “transacción”.
11. For Chispazo, whether a 6- or 7-number multiple play is represented as one ticket, one bet or 6/21 simple combinations, and how the sales files count it.
12. Whether sales counts include only paid/validated bets and how voided, cancelled, refunded, promotional or free entries are treated.

### C. Winner files and reconciliation
13. The daily Chispazo winners-ticket file, if retained, and its schema; explicitly state that the specification describes winner records only.
14. The centinelas/control file and definition of its record count.
15. Whether the winner file records one row per winning ticket, per winning combination, per prize division or another unit.
16. Reconciliation of winner file counts with the public result mask's prize-tier winner counts.

### D. Access and retention
17. Identify the administrative/technical area currently holding the records, the current operator/vendor (if applicable), retention period and archival location.
18. State whether the 2021-described interfaces remain operational, were replaced or migrated, and identify successor datasets.
19. If a requested file does not exist or is no longer retained, identify the applicable retention schedule, disposition record or transfer destination.

Request the date range 2019-01-01 through 2026-12-30 for both Chispazo Clásico and De las Tres. Prefer an existing electronic extract; do not request personal identifiers, account numbers, terminal user credentials or any personal data. If record volume is large, request quarterly or monthly native exports with the data dictionary.

## 4. Draft request text — not submitted

**Subject:** Solicitud de información — archivos históricos de ventas, cancelaciones y participación por sorteo y modalidad de Chispazo

Solicito acceso a versiones electrónicas de los registros existentes de ventas y cancelaciones de Chispazo, desglosados por sorteo y modalidad (Chispazo Clásico y Chispazo De las Tres), para el periodo del 1 de enero de 2019 al 30 de diciembre de 2026.

La solicitud se refiere a los archivos o reportes operativos que ya existan, incluyendo, en su caso, los archivos diarios de ventas y cancelaciones por producto y modalidad, sus secciones de encabezado, detalle y totales, y los reportes por concurso/sorteo que contengan ventas brutas, cancelaciones y ventas netas. Solicito también el diccionario de datos, estructura, nombres y significado de campos, claves de producto/modalidad, unidades de conteo, versiones de esquema y reglas de conciliación.

Para cada sorteo, solicito los campos existentes que permitan identificar producto/modalidad, número y fecha del sorteo, fecha/hora de cierre, importe de ventas brutas, cantidad de transacciones/apuestas/boletos/participaciones (si se conservan por separado), cancelaciones, devoluciones, descuentos, entradas gratuitas o promocionales, ajustes y ventas netas. Solicito que los conteos y montos se entreguen por separado, sin agrupar modalidades.

Solicito la definición operativa de “apuesta”, “participación”, “boleto”, “combinación”, “línea sencilla” y “transacción”, así como el tratamiento de jugadas múltiples de seis o siete números y su equivalencia, si aplica, en combinaciones sencillas. No solicito datos personales de participantes ni identificadores de cuentas individuales.

Adicionalmente, solicito la estructura y, si se conserva, el archivo diario de tickets ganadores de Chispazo y su archivo de control/centinela, junto con la definición exacta de qué representa cada registro y cómo se concilia con el número de ganadores publicado por división de premiación. Entiendo que la especificación técnica consultada describe el archivo de tickets como un archivo de ganadores, no como un archivo de todas las apuestas vendidas; por ello no solicito que se le atribuya contenido distinto al que efectivamente tenga.

La convocatoria técnica LA-006HJY001-E177-2021 describió interfaces diarias de ventas y cancelaciones por producto y modalidad, incluyendo Chispazo Clásico y Chispazo De las Tres, así como reportes por sorteo con ventas brutas, cancelaciones y ventas netas. Solicito confirmar si esas interfaces siguen vigentes, fueron sustituidas o migradas; en su caso, identificar los archivos, reportes o sistemas sucesores y el área responsable de su resguardo.

Si la información no existe, no se conserva, fue transferida o fue eliminada conforme a un catálogo de disposición documental, solicito que se indique expresamente y se identifique el área responsable, el periodo de conservación aplicable y, cuando exista, el acta o registro de transferencia/eliminación correspondiente. Si parte de la información está disponible en datos abiertos, solicito la liga exacta y el diccionario de datos.

Prefiero recibir los archivos en su formato electrónico nativo o en CSV/TSV sin alterar los registros, junto con sus metadatos y diccionario de campos. Si el volumen impide una sola entrega, acepto entregas por mes o trimestre, manteniendo separados los sorteos y modalidades.

## 5. Decision and research implications

**V329 decision: STRONGER ACQUISITION PATH IDENTIFIED.** A first-party technical specification explicitly names the two Chispazo modalities and describes daily sales/cancellation files and draw-level gross/cancelled/net sales fields. This makes a precise request materially more actionable than asking generically for “sales statistics”.

If these records are released, first use them to validate sales denominators and reconcile units. Do not jump directly to a popularity model. A popularity/shared-prize hypothesis additionally requires either anonymized selection aggregates or a sufficiently documented relationship between paid entries and winning-ticket counts. Sales totals alone cannot reveal which combinations players selected.

No edge claim. No predictive model trained. No official request submitted.

## 6. Non-interference

Documentation-only research branch. No modifications to main, canonical history, V294, or PR #240. No source operational data acquired. No tests claimed.
