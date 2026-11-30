# V265 — delta de fuentes primarias y custodia, corte 2026-11-30

**Consulta:** 2026-11-30 08:47 America/Mexico_City.  
**Objetivo:** adquisición y autenticación documental, sin análisis predictivo.  
**Clasificación:** publicación oficial de resultado + norma primaria publicada; **no se adquirió Acta ni registro físico por concurso**.  
**Producción:** `BLOCKED / RESEARCH_ONLY_NO_EDGE`.

## 1. Único concurso nuevo reconciliado

| Campo | Valor | Fuente y límite |
|---|---|---|
| Concurso | **12404** | PDF oficial diario y página de resultados |
| Fecha | **29-11-2026** | Ambas publicaciones |
| Modalidad | **Chispazo Clásico** | Encabezado explícito de la mascarilla PDF |
| Hora programada local | **21:00** | Página oficial de producto; no es hora efectiva |
| Hora real de cierre SICAL | `NOT_CAPTURED` | No se obtuvo Sumario de Cierre |
| Hora real de pesaje/extracción | `NOT_CAPTURED` | No se obtuvo tira, video original ni Acta |
| Resultado publicado | **06 09 18 19 24** | Página oficial y mascarilla |
| Acta del artículo 15 | `NOT_CAPTURED` | No localizada/adquirida en el alcance público consultado |

La página de producto asigna De las Tres a las 15:00 y Clásico a las 21:00. La página de resultados identifica 12404 como el último resultado, fechado 29-11-2026, y señala como próximo sorteo el 30-11-2026. La mascarilla del 29-11 distingue explícitamente 12403 De las Tres y 12404 Clásico. **No se infiere el horario efectivo del concurso 12404 a partir de las 21:00 programadas.**

## 2. Distinción jurídica y documental: la mascarilla no es el Acta

El Reglamento del Concurso Chispazo, última reforma publicada 07-03-2012:
- Artículo 8: el resultado oficial es el asentado en el Acta del artículo 15; los resultados de la web y de la mascarilla son informativos.
- Artículo 15: concluida la ceremonia e identificadas las combinaciones ganadoras, se levanta Acta con antecedentes, resultados e incidencias; intervienen y suscriben el Inspector designado por SEGOB y los funcionarios previstos en el artículo 9.

Por tanto, el PDF diario de 29-11-2026 y la página de resultados se clasifican como **resultado público informativo**. No se elevan a Acta, no sustituyen la firma del Inspector, no acreditan oficio de comisión y no prueban hora real de extracción.

## 3. Fuentes oficiales consultadas y estado de bytes

| Fuente | URL | Tipo / alcance | Respuesta observada | Bytes originales | Tamaño | SHA-256 |
|---|---|---|---|---|---:|---|
| Normateca Sustantivas | https://loterianacional.gob.mx/Normateca/Sustantivas?id=2 | Índice oficial de normas vigentes; fila SGVO-PRO-05, actualización 20-03-2026 | HTML parseado; código HTTP no expuesto por el lector | `NOT_CAPTURED` | `NOT_CAPTURED` | `NOT_CAPTURED` |
| SGVO-PRO-05 Rev.39 | https://loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf | Norma primaria publicada, 38 páginas, DN-07 v09 | PDF parseado; código HTTP no expuesto. Descarga binaria local falló por DNS | `NOT_CAPTURED` | `NOT_CAPTURED` | `NOT_CAPTURED` |
| Reglamento Chispazo | https://www.loterianacional.gob.mx/Documentos/Legal/ReglamentoJuegos/Reglamento-Chispazo.pdf | Norma primaria publicada; última reforma visible 07-03-2012; arts. 8, 9 y 15 | PDF parseado; código HTTP no expuesto. Descarga binaria local no completada | `NOT_CAPTURED` | `NOT_CAPTURED` | `NOT_CAPTURED` |
| Producto Chispazo | https://loterianacional.gob.mx/Chispazo/Chispazo | Página oficial de producto/horarios | HTML parseado; código HTTP no expuesto | `NOT_CAPTURED` | `NOT_CAPTURED` | `NOT_CAPTURED` |
| Resultados Chispazo | https://www.loterianacional.gob.mx/Chispazo/Resultados | Página oficial de resultados; 12404, 29-11-2026 | HTML parseado; código HTTP no expuesto | `NOT_CAPTURED` | `NOT_CAPTURED` | `NOT_CAPTURED` |
| Mascarilla 29-11-2026 | https://www.loterianacional.gob.mx/Documentos/juegos/Concursosysorteos/Mascarillas/resultados%202026-11-29.pdf?v=29112026224414 | PDF oficial diario de resultados; 12403 De las Tres y 12404 Clásico | PDF parseado, Content-Type observado como application/pdf; código HTTP no expuesto. Descarga binaria local falló por DNS | `NOT_CAPTURED` | `NOT_CAPTURED` | `NOT_CAPTURED` |
| Índice de mascarillas | https://loterianacional.gob.mx/Mascarillas/Mascarillas | Índice visible de mascarillas; los diez enlaces visibles cubrían 28-11 a 19-11 | HTML parseado; no se expuso código HTTP | `NOT_CAPTURED` | `NOT_CAPTURED` | `NOT_CAPTURED` |
| Solicitudes de acceso | https://www.loterianacional.gob.mx/Transparencia/SolicitudesAccesoInformacion | Canal institucional de acceso | HTML parseado; no se envió solicitud | `NOT_CAPTURED` | `NOT_CAPTURED` | `NOT_CAPTURED` |

**Intento de captura binaria:** tanto `container.download` como `urllib.request.urlopen` fallaron para los PDF oficiales por `Temporary failure in name resolution` / fallo de resolución DNS. No se obtuvo respuesta HTTP binaria ni bytes. El parser web pudo representar el contenido PDF, pero esa representación no es una captura binaria forense. No se inventan tamaño, status HTTP ni hashes. Todos los hashes de fuente permanecen `NOT_CAPTURED`.

## 4. Mapa de adquisición SGVO-PRO-05 aplicado a concurso 12404

SGVO-PRO-05 Rev.39 está listado en el índice de Normas Sustantivas Vigentes con última actualización 20-03-2026. El procedimiento identifica, entre otros, estos documentos y controles para sorteos electrónicos. Para 12404 no se adquirió ninguno de los registros por concurso:

| Pieza / registro | Estado 12404 | Observación de procedencia |
|---|---|---|
| Acta firmada conforme al art. 15; antecedentes, resultado e incidencias | `NOT_CAPTURED` | No confundir con la mascarilla ni la página de resultados |
| Nombre, firma y oficio de comisión del Inspector SEGOB | `NOT_CAPTURED` | No disponible en las publicaciones del resultado |
| CLSBR140 Relación de Ganadores | `NOT_CAPTURED` | El código se identifica en SGVO-PRO-05, no se obtuvo archivo |
| Firma electrónica de CLSBR140 | `NOT_CAPTURED` | Debe distinguirse de las firmas de suscripción del Acta |
| Sumario de Sorteo (Cierre de Venta) SICAL | `NOT_CAPTURED` | Falta timestamp efectivo de cierre, estado y datos de venta |
| CS-11 Números Ganadores | `NOT_CAPTURED` | Falta original con firmas y número de estuche |
| Sumario de Sorteo posterior | `NOT_CAPTURED` | Falta pantalla/impresión y conciliación |
| Tira de Pesaje | `NOT_CAPTURED` | Faltan pesos esfera a esfera, estuche, báscula y firmas |
| Pantallas SICAL / Selección de Ganadores | `NOT_CAPTURED` | Pedir si hubo discrepancia; no se sabe si ocurrió |
| CS-09 Bitácora de Concursos y Sorteos | `NOT_CAPTURED` | No inferir que no hubo incidencias |
| CS-12 Registro de asistencia a sala | `NOT_CAPTURED` | No hay lista de participantes/accesos |
| CS-14 Cambio de guardia de Dirección General | `NOT_CAPTURED` | El procedimiento lo vincula a suplencia del representante de Dirección General; no generalizarlo a cualquier cambio de turno |
| Bitácoras de acceso/limpieza/mantenimiento | `NOT_CAPTURED` | No hay logs por sala, activo ni fecha |
| Video original continuo desde pesaje hasta sorteo | `NOT_CAPTURED` | El procedimiento exige grabación testigo; la versión editada del sorteo forma parte del Acta |
| Video editado anexo al Acta | `NOT_CAPTURED` | No se localizó pieza del expediente 12404 |
| DVD semanal lunes-domingo y oficio de entrega | `NOT_CAPTURED` | Falta soporte de resguardo/incorporación |
| CLIER195 Información Básica | `NOT_CAPTURED` | Reporte digital semanal identificado por el procedimiento |
| CLSKR170 Resultados Obtenidos | `NOT_CAPTURED` | Reporte digital semanal identificado por el procedimiento |
| CLSAR110 Máscara Ganadora | `NOT_CAPTURED` | Reporte digital semanal identificado por el procedimiento |
| Archivos de participaciones/cancelaciones y firma electrónica | `NOT_CAPTURED` | Falta archivo original, firma, soporte y versión |
| Entrega al Inspector y depósito en caja de seguridad OIC | `NOT_CAPTURED` | Falta recibo de entrega, apertura, extracción, custodios y ledger |
| MJF y formato de firma electrónica del MJF | `NOT_CAPTURED` | Falta soporte diario, hash y custodia |

### Firma electrónica vs. suscripción manuscrita

No se intercambian las categorías:
- **Firmas electrónicas de archivos:** SGVO-PRO-05 describe el algoritmo asociado a los archivos de participaciones/cancelaciones y a CLSBR140. El archivo de participaciones se firma y se deposita en dispositivo entregado al Inspector, con caja de seguridad accesible al OIC; el DVD semanal incorpora CLSBR140 y su firma electrónica.
- **Suscripción del Acta y firmas de registros operativos:** el artículo 15 exige que los funcionarios y el Inspector suscriban el Acta; SGVO-PRO-05 describe firmas/rúbricas en la tira de pesaje y firmas del CS-11. Sin el original físico/digital de 12404 no puede determinarse si las firmas visibles son autógrafas, electrónicas o qué validación tiene cada una. `NOT_CAPTURED`.

## 5. Cadena temporal: no asignar 21:00 a la ejecución efectiva

- Página de producto: 21:00 es la hora programada de Chispazo Clásico.
- SGVO-PRO-05 política 10: para sorteos nocturnos fija cita 21:00, tolerancia 21:05 y límite 22:00 para la asistencia del Inspector; prevé solicitar suplente si no llega. Esto es un control de asistencia, no un registro de hora de extracción.
- Sumario SICAL de cierre debe acreditar hora real de cierre.
- Tira de pesaje, bitácoras, video original y Acta deben permitir reconstruir hora de pesaje y extracción.
- Para 12404, todos esos timestamps efectivos siguen `NOT_CAPTURED`.

## 6. Búsquedas negativas acotadas

Consulta realizada 2026-11-30 en fuentes oficiales y búsqueda web:
1. Normateca vigente, URL anterior: SGVO-PRO-05 sí está listado; no se encontró expediente de concurso en ese índice.
2. Índice de mascarillas, URL anterior: los diez enlaces visibles iban del 28-11-2026 al 19-11-2026. El PDF oficial 29-11-2026 se localizó por búsqueda exacta y se abrió por su URL directa. Esta diferencia de visibilidad del índice no demuestra inexistencia ni falta de publicación.
3. Página de resultados Chispazo: 12404, 29-11-2026, último resultado visible; no contiene el Acta ni anexos físicos.
4. Búsquedas exactas sin resultado coincidente para el expediente 12404:
   - `site:loterianacional.gob.mx "SORTEO NO. 12404" "Acta de Sorteo"`
   - `site:loterianacional.gob.mx "12404" "CS-11" OR "Tira de Pesaje" OR "Relación de Ganadores"`
   - `site:loterianacional.gob.mx "Chispazo Clásico" "30/11/2026" resultados`
   - `site:youtube.com Lotería Nacional Chispazo Clásico 29 noviembre 2026 sorteo 12404`
5. La búsqueda de YouTube devolvió videos del canal verificado Lotería Nacional · Sorteos Electrónicos de concursos antiguos (12252 y 12258, septiembre de 2026), no un video identificado con 12404. Esto es búsqueda negativa acotada, no prueba de que no exista una transmisión o grabación.
6. No se localizaron públicamente para 12404 Acta art.15, oficio del Inspector, CS-11, tira, CS-02, CS-09, CS-12, CS-14, registros RFID, bitácoras de acceso/mantenimiento, firma/archivos de participaciones, DVD semanal ni video original. **No se afirma inexistencia:** faltaría el expediente institucional y/o una respuesta a solicitud de acceso.

## 7. Contador prospectivo Classic con custodia independiente

**Contador calificado en el ledger del repositorio: 0.**

Se revisó `data/prospective-ledger/`: sólo existe el README de protocolo, sin registros por concurso. El concurso 12404 no cuenta: tener resultado oficial publicado no aporta dos salidas congeladas pre-cierre, sellos independientes, timestamps autenticados, hashes limpios ni custodia independiente. No se cuentan sorteos De las Tres. No se crea una entrada retrospectiva.

## 8. V265: campos físicos y validaciones de procedencia pendientes

- Evaluador: `src/v265/CHISPAZO_V265_PHYSICAL_METADATA_EVALUATOR.py`, Git blob SHA-1 `0010b5f07c6cbfcb78201180fbe758d68e61b031`.
- Plantilla: `data/physical-metadata/V265_PHYSICAL_METADATA_TEMPLATE_FULL.csv`, Git blob SHA-1 `0b7e1a05fcabf24d2390c7bd7c6b4c45fab5dbf0`.
- El evaluador exige URL y forma sintáctica de SHA-256, pero no descarga bytes fuente, no recalcula/compara el hash y no valida firma, certificado, sello de tiempo ni ledger institucional.
- La plantilla tiene identificadores planeado/final de estuche, máquina, tipo de esfera, pesos 01–28 y una bandera `rfid_verified`; no contiene el payload original, firma/certificado, versiones de firma, eventos de custodia, recibos de caja OIC, tag-to-number RFID autenticado ni timestamps por esfera de carga/extracción.
- CS-12/CS-14/CS-09, Acta art.15, CLSBR140, DVD semanal, video original y cadena de custodia no están representados como entidades de evidencia enlazadas en el evaluador.
- No se añadieron variables ni se ejecutó análisis estadístico.

## 9. Hashes tipados y preservación

| Objeto | Tipo de hash | Valor | Significado |
|---|---|---|---|
| Evaluador V265 | Git blob SHA-1 | `0010b5f07c6cbfcb78201180fbe758d68e61b031` | Identidad del blob en Git, no integridad de una fuente oficial |
| Plantilla V265 | Git blob SHA-1 | `0b7e1a05fcabf24d2390c7bd7c6b4c45fab5dbf0` | Identidad del blob en Git, no integridad de datos de concurso |
| PDF mascarilla 29-11-2026 | SHA-256 de bytes fuente | `NOT_CAPTURED` | No se obtuvieron bytes |
| PDF SGVO-PRO-05 Rev.39 | SHA-256 de bytes fuente | `NOT_CAPTURED` | No se obtuvieron bytes |
| PDF Reglamento Chispazo | SHA-256 de bytes fuente | `NOT_CAPTURED` | No se obtuvieron bytes |
| Acta/anexos 12404 | SHA-256 de bytes fuente | `NOT_CAPTURED` | No se obtuvieron documentos |

Histórico canónico `data/history/Chispazo_through_12249.csv`: se verificó que el Git blob SHA-1 en `main` y en la rama de investigación sigue siendo `2f5ff5bfbd779fe505736398e417b7211955958e`. No se editó el CSV ni V294.

## 10. Próximo bloqueo concreto

La adquisición pública de la mascarilla sólo confirma qué resultado se publicó. Para superar el bloqueo se requiere acceso institucional al expediente 12404 (o a una muestra definida de concursos) con Acta del artículo 15, oficio del Inspector, anexos, archivos originales de participaciones/cancelaciones y firmas, DVD semanal, registros de acceso/custodia OIC, video original, identificación RFID, pesaje individual y metrología. El borrador de solicitud ya existente sigue **NO PRESENTADO**; no se envió correo ni comunicación a terceros.

**Decisión:** `BLOCKED / RESEARCH_ONLY_NO_EDGE`.
