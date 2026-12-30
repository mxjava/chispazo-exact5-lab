# V331 — Operational Records Access Blueprint (2026-12-30)

## Decision

Do not make identification of a post-2026-09-30 SICAL successor a prerequisite for obtaining historical Chispazo operational records. The 2024 first-party technical specification establishes that Lotería Nacional was to receive daily sales/cancellation interfaces and named Chispazo sales and integrity files. The access route should therefore start with the records held by Lotería Nacional, including its own receiving, reconciliation, archive, migration and contract-administration records. The current contractor may be relevant, but it is not the only possible custodian.

This is an acquisition plan, not evidence that the files have already been obtained. No transparency request has been submitted. No data files, signatures, manifests, SFTP receipts, or migration acceptance records have been downloaded or authenticated.

## First-party technical evidence

Source: Lotería Nacional, procurement LA-06-HJY-006HJY001-T-259-2024, official technical specification:
https://www.loterianacional.gob.mx/Documentos/Legal/AdqLic/LA-06-HJY-006HJY001-T-259-2024.PDF

1. Section 14, printed pp. 143–144 / PDF around pp. 143–144, states that the service provider transfers interfaces to Lotería Nacional over SFTP; if Lotería Nacional detects an anomaly, authorized staff can request retransmission. It defines daily product/modality sales and cancellation files with header, detail and totals sections, ASCII comma-separated format, and explicitly lists Chispazo de las Tres and Chispazo Clásico. The actual field schema is not set out in that paragraph and must be requested rather than inferred.

2. Printed pp. 81–83 / PDF around pp. 81–83 list:
   - `CHISPAZO_SALES_<yyyymmdd>.MD5`, delivered 30 minutes after each sales close.
   - `CHISPAZO_SALES_<yyyymmdd>.PAP`, delivered 40 minutes after each sales close.
   - `CHISPAZO_PAYMENTS_<yyyymmdd>.PAP`, daily by 09:00.
   - `CENTINELA_18_<draw_nbr>.TXT`, `MASK_18_<draw_nbr>.TXT`, and `TICKETS_18_<draw_nbr>.TXT`, delivered after each contest/draw, with a stated one-hour tolerance after winning numbers are entered in Enterprise Series of PSICAL.

3. Printed pp. 35–36 / PDF around pp. 35–36 require at least six years of historical migration and state that the outgoing provider must facilitate migration. The fields identified include sales, winners, incidents, general sales-terminal information and prizes paid. The same paragraph says transaction information must remain complete for the periods specified by the technical annex; it does not itself establish that every raw transaction field is retained for six years. Do not overstate this.

4. The winning-ticket interface must not be confused with a full all-ticket sales ledger. The technical specification separately defines daily product/modality sales and cancellation files, and separately names the website tickets/mask/centinela files. The schema and population of each file must be obtained before any statistical use.

## Procurement and continuity evidence

- The SICAL award notice identifies IGT México Lottery, jointly with IGT Global Solutions Corporation, as awardee for procedure LA-06-HJY-006HJY001-T-259-2024, with an award maximum of MXN 2,205,167,856.45 for 2024–2026:
  https://dof.gob.mx/nota_detalle_popup.php?codigo=5741908
- The public record for contract C-2024-00134979 reports a term from 2024-11-01 through 2026-09-30:
  https://postor.com.mx/licitacion/la-06-hjy-006hjy001-t-259-2024
  The dates should be confirmed against the executed contract and any amendments, which are requested below.
- Lotería Nacional's 2026 procurement LA-06-HJY-006HJY001-N-223-2026 concerns support to electronic commercial channels through 2026-12-31. Its project text does not establish that it is a replacement SICAL core wagering-capture contract. It must not be represented as the successor without the award, executed contract and technical annex:
  https://www.loterianacional.gob.mx/Documentos/Legal/AdqLic/LA-06-HJY-006HJY001-N-223-2026.PDF

## Acquisition strategy: multiple custodians, not just the vendor

Direct the request to Lotería Nacional's Unidad de Transparencia and explicitly route the search to:
- Dirección de Tecnología de la Información y Comunicaciones / Gerencia de Sistemas (technical owner and receiving SFTP interfaces);
- contract administrator and area validadora for SICAL;
- Gerencia de Recursos Materiales (procurement, executed contract, amendments, handover);
- Subdirección General de Administración y Finanzas / financial reconciliation (gross sales, cancellations, net sales, payment and settlement);
- Coordinación de Archivos and records-management area (transfer, retention schedule, archive inventories, migration evidence);
- current and outgoing service providers, but only as a parallel source where government-held records are incomplete.

The official contact page identifies the Unidad de Transparencia at unidad.transparencia@loterianacional.gob.mx, telephone 55 5482 0000 extensions 4920 and 4925:
https://loterianacional.gob.mx/Transparencia/UnidadTransparencia

## Ready-to-submit information request (Spanish)

**Asunto sugerido:** Interfaces, archivos diarios de ventas/cancelaciones y evidencia de migración histórica de Chispazo Clásico y Chispazo de las Tres (2019–2026)

**Texto:**

Solicito acceso, en formato electrónico reutilizable (CSV, TXT, PAP u otro formato nativo disponible), a los documentos, bases, archivos e informes existentes que obren en poder de Lotería Nacional y que permitan conocer las ventas y cancelaciones de Chispazo Clásico y Chispazo de las Tres, para el periodo del 1 de enero de 2019 al 30 de diciembre de 2026.

La solicitud se formula con base en las interfaces descritas en la sección 14 y en la relación de archivos del Anexo Técnico de la licitación LA-06-HJY-006HJY001-T-259-2024. En particular, solicito:

**A. Archivos operativos y diccionarios**
1. Los archivos diarios de ventas y cancelaciones por producto y modalidad que incluyan Chispazo Clásico y Chispazo de las Tres, incluidos los archivos equivalentes a `CHISPAZO_SALES_<yyyymmdd>.PAP`, en la versión nativa que obre en poder de Lotería Nacional.
2. Los archivos de integridad asociados, incluidos los equivalentes a `CHISPAZO_SALES_<yyyymmdd>.MD5`, así como diccionarios de datos, layouts, catálogos, versiones, reglas de validación y documentos que expliquen cada campo y cada sección (encabezado, detalle y totales).
3. Los archivos `CENTINELA_18_<draw_nbr>.TXT`, `MASK_18_<draw_nbr>.TXT` y `TICKETS_18_<draw_nbr>.TXT`, o sus equivalentes vigentes, junto con sus especificaciones y una explicación expresa de qué registros incluye y excluye cada uno.
4. Los reportes diarios y por concurso de ventas brutas, cancelaciones, ventas netas, participaciones/apuestas registradas, pagos y premios, desglosados por modalidad cuando ese desglose exista.

**B. Datos de selección comprada, en versión no identificable**
5. Si los archivos de ventas contienen las selecciones numéricas efectivamente compradas, solicito una copia anonimizada o una extracción sin nombres, teléfonos, correos, identificadores de clientes, números de cuenta, datos bancarios, direcciones, IP u otros datos personales. Conservar únicamente los campos operativos necesarios: identificador del concurso, fecha y modalidad; combinación seleccionada o representación equivalente; cantidad de participaciones de esa selección; importe; canal de venta; marca temporal disponible; estado de venta/cancelación y cualquier indicador de jugada múltiple.
6. Si no existe o no es posible entregar el detalle anonimizado de cada participación, solicito como alternativa la tabla agregada por concurso, modalidad y combinación de cinco números, con el número de participaciones vendidas por combinación; y, como segundo nivel de alternativa, conteos por número, pares/triples y distribución de patrones, indicando claramente la unidad de conteo y si se excluyen cancelaciones, devoluciones, jugadas gratuitas o promocionales.
7. No solicito información que identifique a compradores ni datos personales. Acepto la supresión o disociación de cualquier campo protegido, siempre que se entregue el resto de la información pública en versión parcial.

**C. Custodia, entrega, conciliación y migración**
8. Inventario de archivos generados y recibidos, bitácoras de transferencia SFTP, acuses de recepción, reportes de retransmisión/rechazo, validaciones de totales, conciliaciones y constancias de aceptación, para los archivos solicitados.
9. Documentos que acrediten la migración histórica mínima de seis años prevista en el Anexo Técnico de 2024: fecha de ejecución, sistemas origen/destino, periodo y entidades migradas, conteos de registros, conciliaciones, incidencias, diferencias, pruebas, acta o constancia de aceptación y responsable de validación.
10. Contrato C-2024-00134979 en versión pública, anexos, convenios modificatorios, ampliaciones, prórrogas, actas de entrega-recepción, cierre, terminación, transición, devolución o destrucción de información y cualquier documento que determine quién conserva los datos al concluir la vigencia.
11. Identificación del área que actualmente administra, custodia y puede extraer los registros históricos de Chispazo, así como el nombre del sistema vigente y del proveedor actual, si existe contrato vigente para esa función.

**D. Alcance de búsqueda y entrega parcial**
12. Solicito que la búsqueda comprenda tanto los archivos que obran directamente en Lotería Nacional como aquellos recibidos de proveedores y almacenados en sus repositorios, respaldos, sistemas financieros, sistemas de operación, sistemas de conciliación o archivos institucionales.
13. Si parte de la información está en poder de un proveedor por cuenta de Lotería Nacional, solicito se indique qué parte, qué contrato la regula y qué unidad administrativa es responsable de obtenerla.
14. Si algún archivo no existe, fue depurado o no se conserva, solicito que se informe expresamente qué periodo falta, qué política o instrumento archivístico sustentó la baja/eliminación, la fecha, el área responsable y si existe respaldo o copia migrada.
15. Si el volumen impide la entrega en una sola respuesta, solicito entrega por bloques anuales o mensuales, comenzando por 2026 y 2025, y posteriormente 2024–2019. Solicito no negar íntegramente la información por contener algún campo confidencial: entréguese versión pública, disociada o agregada.
16. Si algún numeral no corresponde a documentos existentes o se considera que exige elaborar un documento nuevo, solicito que se entregue la información fuente existente y se identifique por separado el numeral no disponible, sin detener la atención de los demás numerales.

La finalidad es realizar un análisis estadístico independiente, agregado y no identificable de ventas y selecciones por concurso. No se solicita acceso a cuentas, sistemas internos en vivo ni datos personales de participantes.

## Minimum viable release if full files are withheld

If Lotería Nacional declines raw files or says they are operationally sensitive, do not abandon the path. Request these progressively less granular deliverables:
1. By draw and modality: gross sales, cancellations, net sales, number of participations, number of transactions, free/promotional participations, and prizes paid.
2. By draw and modality: frequency table of each 5-number combination sold (no ticket IDs or customer data).
3. By draw: per-number selection counts, pair counts, triple counts, and count of duplicate/identical selections.
4. Periodic snapshots of the above (daily, weekly or monthly), preserving exact definitions and denominators.
5. A small sample of the native file layout with synthetic or redacted values, plus the complete field dictionary and validation rules.

This fallback is still useful for testing whether players' selected combinations depart from uniform random selection. It is not itself evidence that the physical draw mechanism is biased or that future winning numbers can be predicted.

## Acceptance gates before research use

Do not use a dataset to claim ticket-popularity structure until all applicable checks pass:
- Verify byte-level source, origin, acquisition date, media type, file hash and custodial chain.
- Match per-file headers, detail counts and totals to the source's MD5 and reconciliation records where available.
- Reconcile draw counts, sales/cancellation totals and modality to independent official results and accounting records.
- Verify whether sales rows mean individual lines, tickets, transactions, systems, shares or multi-play units; deduplicate only using documented keys.
- Identify the inclusion/exclusion treatment for cancelled, refunded, void, free, promotional, repeated and multi-play entries.
- Keep sales-selection distributions separate from the physical drawing outcome distribution.
- Lock the schema and analysis protocol before looking at outcome correlations; reserve a prospective holdout.
- No change to canonical history, V294, or existing model gates.

## Limits and current status

- The procurement specification proves that the interfaces were required by the 2024 contract; it does not prove that every historical file was actually delivered, retained, migrated or is publicly disclosable.
- The current identity of the SICAL successor/operator/custodian after 2026-09-30 remains unverified.
- The 2026 electronic-channel support procurement is not treated as a SICAL successor absent contract-level proof.
- This document prepares the strongest records-based request; it has not been submitted.
- Documentation only. No tests claimed.


## 2026 organizational routing and archive search

The February 2026 Lotería Nacional General Organization Manual (SAF-MAN-12, public, issued February 2026) identifies concrete areas that should be named in the search. This materially improves the request: it can no longer be routed only to an unspecified “SICAL area”.

- **Technology / source systems:** Dirección de Tecnologías de la Información y Telecomunicaciones; Gerencia de Sistemas; Subgerencia de Sistemas Sustantivos; Departamento de Desarrollo de Sorteos Electrónicos.
- **Technology / operations and logs:** Gerencia de Operación y Tecnología; Subgerencia de Operación de Sistemas de Sorteos Electrónicos; Departamento de Centro de Monitoreo; Subgerencia de Base de Datos; Departamento de Administración de Centro de Cómputo.
- **Sales and historical sales statistics:** Dirección de Ventas; Gerencia de Ventas de Lotería Electrónica; Subgerencia de Comercio Electrónico. The manual assigns the electronic lottery sales management strategic analysis of sales and integration of historical statistical reports.
- **Draw operations and control:** Dirección de Operación de Concursos, Juegos y Sorteos; Gerencia de Operación de Concursos, Juegos y Sorteos; Subgerencia de Operación de Concursos, Juegos y Sorteos Electrónicos e Instantáneos; and the Gerencia de Control de Marcas de Juegos y Sorteos / relevant responsible unit. The manual describes operational compilation and historical information functions in its games-and-draws organization.
- **Financial reconciliation:** Dirección de Recursos Financieros; Gerencia de Contabilidad; Departamento de Contabilidad de Ingresos; Gerencia de Crédito y Cobranza; Departamento de Lotería Electrónica.
- **Contract and transition records:** Dirección de Recursos Materiales y Servicios Generales; Gerencia de Adquisiciones; the SICAL contract administrator and technical area identified in the executed contract.
- **Archives:** the institutional Coordinación de Archivos and current archival inventories. Lotería Nacional's public “Instrumentos de Control y Consulta Archivística” page lists the Cuadro General de Clasificación Archivística, CADIDO, Inventario de Archivo de Trámite and Inventario de Archivo de Concentración. The inventory links were present but the PDF endpoints returned an anti-automation security page during this research; no inventory rows were inspected. Request the current, complete inventories and retention schedules directly rather than assume the older published instruments are current.

Official references:
- February 2026 General Organization Manual:
  https://www.loterianacional.gob.mx/documentos/Manual_de_Organizacion_General_de_Loteria_Nacional.pdf
- Official archival instruments and inventory index:
  https://www.loterianacional.gob.mx/Transparencia/InstrumentosControlConsultaArchivistica

### Add this sentence to the information request

“Para evitar una búsqueda limitada a una sola unidad o al proveedor histórico, solicito que el requerimiento se turne y se realice búsqueda documentada, al menos, en la Dirección de Tecnologías de la Información y Telecomunicaciones (Gerencia de Sistemas, Subgerencia de Sistemas Sustantivos, Departamento de Desarrollo de Sorteos Electrónicos, Gerencia de Operación y Tecnología, Subgerencia de Operación de Sistemas de Sorteos Electrónicos, Departamento de Centro de Monitoreo y Subgerencia de Base de Datos); Dirección de Ventas (Gerencia de Ventas de Lotería Electrónica y Subgerencia de Comercio Electrónico); Dirección de Operación de Concursos, Juegos y Sorteos; Dirección de Recursos Financieros (Gerencia de Contabilidad y Departamento de Contabilidad de Ingresos); Dirección de Recursos Materiales y Servicios Generales (Gerencia de Adquisiciones); Coordinación de Archivos; y áreas administradoras/validadoras del contrato SICAL. Solicito que se identifique qué unidad respondió por cada grupo documental y qué repositorios físicos o electrónicos fueron consultados.”

### Important scope refinement

The procurement's own contract annex and the 2026 organization manual support a multi-owner search. The manual is an organizational routing instrument, not proof that each named area actually holds every requested field. Ask the agency to identify the actual owner and search locations in its response. The public archival inventory index is evidence that formal inventories exist; because their PDF endpoints could not be inspected here, it is not evidence that any particular SICAL or Chispazo record-series entry exists.
