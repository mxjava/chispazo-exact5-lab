# V334 — Pre-draw Complete Participation Snapshot and Custody Chain (2026-12-30)

## Executive decision

The highest-value evidence found so far is in the official Chispazo regulation that Lotería Nacional itself continues to publish and list in its current Marco Jurídico. Article 9, for the ordinary 5-of-28 Chispazo draw, describes a per-draw file containing **all participations registered** in the central online transaction-capture system, generated immediately after the sales close, assigned an electronic integrity signature, copied to a storage device and deposited with the Inspector in a safe accessible only to the Órgano Interno de Control (OIC) before the draw. Article 7 states that a ticket records the participant's selected numbers, ticket ID and amount paid. Article 6 says the electronic participation record is stored in the central capture system.

This is the most direct route to historical purchased-combination data. It should supersede a broad, low-yield request for “sales statistics” as the top acquisition priority. Request each contest's participation snapshot and custody evidence from Lotería Nacional and the OIC, with privacy-safe selection-level extraction or per-combination aggregates as the fallback.

## Authoritative sources and legal-status qualification

1. Lotería Nacional's current Marco Jurídico page lists "Reglamento del Sorteo Chispazo de Pronósticos para la Asistencia Pública" and states its last published reform was 7-Mar-2012:
   https://www.loterianacional.gob.mx/Home/MarcoJuridico

2. Lotería Nacional's currently hosted regulation:
   https://loterianacional.gob.mx/Documentos/Legal/ReglamentoJuegos/Reglamento-Chispazo.pdf

3. Relevant clauses in the currently hosted official text:
   - Article 5: ordinary Chispazo participation selects 5–7 distinct numbers between 1 and 28; a simple play is five numbers, and 6/7 number plays expand to 6/21 simple combinations.
   - Article 6: capture terminals store an electronic record in the central online transaction-capture system; other electronic commercializer channels transmit participation data to the central system.
   - Article 7: the ticket includes the participant's selected numbers, ticket identification number and amount paid, as well as security keys.
   - Article 9 (ordinary Chispazo, not the separate Multiganador chapter): at draw-time, with an Inspector present, 28 numbered spheres are placed in the urn; after the sales close blocks new entries, a file of all participations registered for the draw is generated and digitally/electronically signed to guarantee integrity. The signature is put on a storage device delivered to the Inspector and deposited in a safe accessible only to the OIC. Five spheres are then selected at random. The participation file is also deposited on a storage device in that safe.
   - Article 10: after the draw, winning participations are identified.
   - Article 15: an official act records the draw background, results and any incidents.

4. Important legal/textual caveat: the official regulation says its last reform is 7-Mar-2012. The text also has residual older wording in Article 2 referring to "25" numbers, while Articles 5 and 9 explicitly describe the operative 1–28, five-number draw. Lotería Nacional's current game materials and the game as operated use 1–28. This inconsistency is a reason to request confirmation of the currently applicable consolidated regulation and any later administrative rules; it is not a reason to disregard the clearly worded Article 9 process. No later amendment was located in the agency's current legal framework as of this research date.

5. The Article 9 deposit clause applies to ordinary Chispazo. Do not confuse it with Articles 34–35 in the separate Chispazo Multiganador chapter, which also refer to records and draw procedure but are not the basis of this V334 finding.

## Why this is decisive for data acquisition

The prior data strategy had multiple indirect paths:
- sales TXT and SICAL files;
- daily sales cube exports;
- SILNI / GRP reconciliations;
- CA-01 through CA-08 operational monitoring.

Article 9 identifies a much more direct per-draw artifact: a sealed, electronically signed snapshot of all registered participations immediately after sales closure and before the winning numbers are drawn. When combined with Articles 6 and 7, it gives a grounded basis to ask for the actual purchased combinations or an anonymized extraction, rather than infer selections from revenue or winner counts.

The regulation does not itself publish the archive schema, signature algorithm, record count, retention period, current physical/digital custody location or whether every historical file is still retained. Those items must be requested and authenticated. It also does not prove that every file was generated and correctly deposited in practice on every draw.

## Targeted information request — priority A (Spanish)

**Título sugerido:** Archivos íntegros de participaciones Chispazo generados después del cierre de ventas (artículo 9 del Reglamento), firmas electrónicas y cadena de custodia, por concurso y modalidad

**Texto listo para presentar:**

Con fundamento en los artículos 6, 7, 9, 10 y 15 del Reglamento del Sorteo Chispazo que Lotería Nacional publica en su Marco Jurídico, solicito acceso a los archivos, bases de datos, reportes, índices, constancias y documentos existentes relacionados con el archivo de todas las participaciones registradas para cada sorteo de Chispazo, que el artículo 9 prevé generar inmediatamente después del cierre de ventas, asignar una firma electrónica para garantizar su integridad y depositar en un dispositivo de almacenamiento bajo la custodia indicada en ese artículo.

El alcance solicitado es para **todos los concursos de Chispazo Clásico y Chispazo De las Tres del 1 de enero de 2019 al 30 de diciembre de 2026**, distinguiendo siempre el número de concurso, fecha, hora y modalidad.

**A. Archivo íntegro y estructura**
1. Para cada concurso, copia electrónica del archivo de participaciones generado tras el cierre de ventas conforme al artículo 9, en su formato nativo si obra en poder de Lotería Nacional o del OIC. Si existen versiones original, copia de resguardo, migrada, restaurada o de consulta, solicito se identifique cada una por separado.
2. Layout, diccionario de datos, esquema, catálogo de campos, versión del formato y manual técnico de los archivos. Solicito identificar, al menos, los campos existentes para: número de concurso, modalidad, fecha/hora del registro, combinación seleccionada, número de participaciones simples, modalidad de jugada múltiple, identificador de boleto, importe pagado, canal de venta, estado de la participación, cancelación/devolución/reverso y marca de tiempo de cierre.
3. En caso de que el archivo contenga identificadores personales o datos protegidos, solicito versión pública disociada que conserve las cinco cifras seleccionadas por cada participación, el concurso, modalidad y campos operativos no identificables. No solicito nombres, teléfonos, correos, domicilio, cuenta, datos bancarios, IP ni identificadores de comprador.
4. Si no es posible entregar el detalle disociado por participación, solicito la tabla agregada por concurso y modalidad que indique el número de participaciones vendidas para cada combinación sencilla de cinco números del universo 1–28, incluyendo combinaciones con cero ventas si el sistema permite esa extracción. Para jugadas múltiples de seis o siete números, solicito el método documentado con el que se desglosan o cuentan las combinaciones sencillas para evitar doble conteo.
5. Si el archivo de un concurso no existe, solicito respuesta por concurso indicando expresamente el periodo faltante, formato utilizado, sistema que lo generaba, fecha de eventual eliminación/depuración, política de retención y unidad responsable.

**B. Firma electrónica e integridad**
6. Para cada archivo, copia de su firma electrónica, certificado(s), sello de tiempo, manifiesto, hash o mecanismo de verificación que obre en poder de la autoridad; algoritmo, formato y manual de validación; versión del sistema que generó el archivo; fecha/hora de cierre y de generación.
7. Conteo de registros/participaciones y tamaño en bytes del archivo de cada concurso; informes de validación, errores, rechazos, reintentos, correcciones o regeneraciones y cualquier comparación entre el original y sus copias.

**C. Dispositivo y cadena de custodia**
8. Inventario de los medios de almacenamiento utilizados para depositar los archivos del artículo 9 por concurso, incluyendo identificador del medio (con datos sensibles de seguridad disociados), fecha y hora de generación, entrega al Inspector, recepción, depósito, localización archivística y eventual recuperación.
9. Actas, acuses, recibos, registros, bitácoras o constancias de entrega, recepción, sellado, depósito, consulta, apertura, retiro, copia, transferencia y devolución de esos medios; identidad por cargo de los servidores públicos y autoridad inspectora que intervinieron, protegiendo datos personales cuando corresponda.
10. Identificación del área y autoridad que conserva actualmente los originales, las copias y las llaves/administración de la caja de seguridad o repositorio equivalente. Solicito que se aclare si el OIC conserva los dispositivos originales o si hubo transferencia a otro repositorio o custodio.
11. Para el periodo posterior al término identificado del contrato SICAL 2024–2026, solicito la identificación del sistema, área y proveedor que generan los archivos de participaciones, y los instrumentos de transición/migración y aceptación que garantizaron continuidad de la función.

**D. Conciliación con resultados**
12. Copia del acta oficial de cada concurso conforme al artículo 15 y documentos de identificación de participaciones ganadoras, a fin de contrastar el archivo de participaciones cerrado antes de la extracción con el resultado asentado en el acta.
13. Totales de ventas y número de participaciones del archivo sellado, conciliados contra cierre SICAL, CA-01, archivos de ventas, cubos de ventas, SILNI, balances firmados y registros GRP, cuando existan. Solicito diferencias y su resolución.

**E. Búsqueda institucional coordinada**
14. Solicito turno y búsqueda coordinada en Lotería Nacional y, en el ámbito de su competencia, el OIC, incluyendo la Dirección de Tecnologías de la Información y Telecomunicaciones; Subgerencia de Operación de Sistemas de Sorteos Electrónicos; Departamento de Desarrollo de Sorteos Electrónicos; Centro de Monitoreo; Dirección de Operación de Concursos, Juegos y Sorteos; Coordinación de Archivos; área administradora del contrato SICAL y unidad custodiante de los dispositivos mencionados por el artículo 9.
15. En caso de que el OIC sea un custodio distinto o la documentación no obre en Lotería Nacional, solicito se indique la unidad exacta y el procedimiento institucional para acceder a los archivos sin requerir acceso a sistemas productivos.
16. Si el volumen es elevado, solicito entrega escalonada por modalidad, empezando por 2026 y 2025 y posteriormente 2024–2019. La falta de una parte no debe impedir la entrega de las restantes.

La finalidad es un estudio estadístico independiente, agregado y no identificable de las combinaciones efectivamente adquiridas. No se solicitan datos personales de compradores ni credenciales o accesos a sistemas internos. Acepto una versión pública disociada o agregada que conserve las selecciones y los conteos por combinación.

## Targeted acquisition from the OIC

Because Article 9 assigns the secure device to a safe accessible only to the OIC, the OIC must be treated as a direct potential record custodian, not merely as a recipient copied on the Lotería Nacional request. The agency request should ask for referral or coordinated search; a separate transparency request should be prepared to the OIC for:
- per-contest storage device inventory;
- seal/deposit/receipt/access/withdrawal logs;
- signature/hash verification records;
- preservation, digitization and archive copies;
- any OIC audit/review reports identifying missing or inconsistent participation files;
- current custodian and legal basis for retention.

No request has been submitted to Lotería Nacional or OIC.

## Analysis design if the files are released

The archive would allow three distinct analyses, which must not be conflated:

1. **Sales popularity:** estimate (Q_t(c)), the market share of each five-number combination (c) purchased for draw (t). This can reveal favorite patterns and duplicate selections.
2. **Prize-sharing exposure:** if winners are drawn independently of purchased selections, popular choices may have more co-winners and lower per-winning-line share in shared-prize tiers. This is an economics/prize-division question, not an increase in draw probability.
3. **Physical draw fairness:** compare winning outcomes with the uniform null and physical-regime covariates, independent of player choice frequencies. Purchased combinations cannot establish physical bias.

Normalization is mandatory:
- expand 6/7-number multiple tickets into their 6/21 simple combinations;
- distinguish tickets, participations, simple lines, multi-play units, transactions and cash amounts;
- reverse cancelled/void/refunded participations according to documented timestamps and status;
- remove duplicates only with documented participation keys;
- confirm each record was captured before the sales cutoff and before the draw.

Use selection popularity only after the full per-draw population is reconciled to signed file metadata. For draw-bias tests, lock a separate protocol and prospective holdout. No post-hoc winner-dependent subgroup search.

## Boundaries and open questions

- The official Marco Jurídico currently lists the Chispazo regulation and says its last published reform is 7-Mar-2012. It is not a newly amended 2026 text. The legal status should be reconfirmed with the agency, including any administrative rules or operating instructions after 2012.
- The ordinary Chispazo Article 9 is the target; Article 34 in the separate Multiganador section is not used as the basis here.
- The Article 9 text gives a compelling basis for existence of a per-draw archive and custody process. It does not prove actual preservation/completeness for all draws since 2019.
- No original participation file, signature, storage device, custody log or raw selection records have been acquired or authenticated.
- No PNT request has been submitted.
- No model advantage is asserted; the result file does not predict future draws.
- Documentation only. No code test claimed.
- No changes to `main`, canonical history, or V294. No merge.

## Public source links

- Legal framework:
  https://www.loterianacional.gob.mx/Home/MarcoJuridico
- Chispazo regulation:
  https://loterianacional.gob.mx/Documentos/Legal/ReglamentoJuegos/Reglamento-Chispazo.pdf
- 2024 SICAL technical specification:
  https://www.loterianacional.gob.mx/Documentos/Legal/AdqLic/LA-06-HJY-006HJY001-T-259-2024.PDF
- SICAL operational procedure index:
  https://comercializadores.loterianacional.gob.mx/Normateca/Sustantivas?id=2
