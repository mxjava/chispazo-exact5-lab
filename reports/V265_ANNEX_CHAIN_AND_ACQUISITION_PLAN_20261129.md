# V265 — nueva extracción normativa y diseño de adquisición por expediente
**Fecha de consulta:** 2026-11-29  
**Clasificación:** evidencia normativa primaria publicada + diseño derivado de solicitud; no se adquirieron registros de concurso.  
**Estado:** BLOCKED / RESEARCH_ONLY_NO_EDGE.

## 1. Hallazgo nuevo: inventario explícito de anexos del Acta para Chispazo

Fuente: Lotería Nacional, SGVO-PRO-05, revisión 39, tipo PÚBLICO, DN-07 versión 09, 38 páginas, fecha de publicación visible 20-03-2026.  
Índice oficial de vigentes: https://loterianacional.gob.mx/Normateca/Sustantivas?id=2  
PDF oficial: https://loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf

La tabla de la política 11/12 y la actividad 24.1 identifican, para Chispazo, los anexos que deben integrarse al expediente:
- Sumario de Sorteo (Cierre de Venta).
- Números Ganadores de los Sorteos CS-11.
- Sumario de Sorteo.
- Tira de Pesaje.
- Relación de Ganadores y su Firma Electrónica en el paquete digital semanal.

La política 11 establece Acta de Sorteo con lugar, fecha y horario, nombres/roles/firmas de funcionarios y nombre/firma/número de oficio de comisión del Inspector SEGOB; la Relación de Ganadores se adjunta al Acta. La política 13 establece cómo tratar diferencias entre SICAL y el sistema de Selección de Ganadores: usar el dato del proceso administrativo de Selección de Ganadores para generar el Acta, anexar la pantalla SICAL y solicitar aclaración al prestador SICAL. La política 14 define incidencia como hecho fuera del procedimiento que afecte resultados y ordena registrarla en el apartado de incidencias del Acta. La política 15 permite firma al siguiente día hábil, con máximo cinco días hábiles, cuando no sea posible imprimir el Acta en el momento y siempre que los resultados no estén comprometidos.

## 2. Dos flujos de firma electrónica que no deben confundirse

**A. Archivos de Participaciones y Cancelaciones (antes de la ceremonia):**
- El procedimiento indica que se reciben firmas electrónicas de esos archivos.
- Se copian a la carpeta del sorteo y se genera el formato “Firmas Electrónicas”.
- Se graba un CD y se imprime el formato con fecha y verificación de coincidencia de los cuatro dígitos iniciales y finales.
- El CD y un ejemplar impreso se entregan al Inspector SEGOB para depósito en caja de seguridad bajo resguardo del OIC; otro ejemplar queda en DTT.
- La política 8 indica expresamente que la firma electrónica del archivo de participaciones se graba antes de la celebración del sorteo.

**B. Relación de Ganadores y firma electrónica (paquete semanal posterior):**
- La política 12 indica que los reportes anexos a las Actas y la firma electrónica de la Relación de Ganadores de los sorteos del día se graban en DVD.
- El DVD contiene información de lunes a domingo, se entrega semanalmente mediante oficio firmado por el titular de DTT a la Gerencia de Operación de Concursos, y se adjunta a las Actas para resguardo.
- Para Chispazo, la tabla identifica la Relación de Ganadores (CLSBR140) y reportes digitales asociados: Información Básica (CLIER195), Resultados Obtenidos (CLSKR170) y Máscara Ganadora (CLSAR110).

No se presume que una firma digital o el CD/DVD haya sido adquirido. El procedimiento describe su generación y resguardo; falta el soporte por concurso, su certificado, validación criptográfica, timestamp verificable y cadena de custodia.

## 3. CS-02 y pesaje: nuevo detalle útil para adquisición

La actividad 1.1–2.3 identifica CS-02 como “Inspección diaria del funcionamiento de los equipos de sorteo”. El plan de calidad fija frecuencia “antes de cada sorteo”; si un elemento no cumple, se sustituye el equipo o la báscula. La actividad 3.1 confirma número de sorteo y estuche inicialmente previsto. Tras el cierre SICAL, actividad 5.1 inicia el pesaje esfera por esfera y en orden numérico. Si el peso no cumple, actividad 5.3 comunica el cambio de estuche y vuelve a la actividad 4.1 (cierre SICAL); la tira se firma y anexa al Acta si el pesaje es conforme.

Consecuencia para V265: solicitar CS-02 con identificación individual de máquina y báscula, decisión de aceptación/reemplazo, ID original y sustituto, hora y firmas. Solicitar tanto el estuche inicial como el final, con motivo y timestamp de sustitución. El dato final es post-cierre y no debe alimentar predictor pre-cierre.

## 4. Solicitud por expediente, no por formato suelto

La página oficial de Lotería Nacional ofrece el canal institucional “Solicitudes de Acceso a la Información”:
https://loterianacional.gob.mx/Transparencia/SolicitudesAccesoInformacion

Esta página indica que allí se puede solicitar información pública y datos personales y remite al procedimiento. No se presentó solicitud en este ciclo.

Propuesta de solicitud acotada: para una lista de concursos identificados por **fecha, número y modalidad explícita (Chispazo Clásico 21:00 / De las Tres 15:00)**, requerir copia digital nativa o escaneo íntegro de:
1. Acta firmada y todos sus anexos.
2. Sumario de cierre SICAL y sumario de sorteo.
3. CS-11 original firmado, con cuatro ejemplares o constancias de distribución.
4. Tira de Pesaje completa, incluyendo todos los intentos y estuches sustituidos.
5. CS-02 y datos de identificación de máquina, báscula y equipo sustituto.
6. Archivo de participaciones/cancelaciones, formato de Firmas Electrónicas, CD/DVD y actas/constancias de depósito y extracción de caja de seguridad.
7. Relación de Ganadores y firma electrónica, DVD semanal, oficio de entrega y constancia de incorporación al Acta.
8. Video original continuo desde pesaje hasta finalización del sorteo, metadatos, política de retención y registro de acceso/copia.
9. CS-09, CS-12, CS-18 y cualquier incidencia, aclaración SICAL o reporte de sustitución.
10. Inventario de RFID, tabla de mapeo tag-activo-número, logs de lectura y timestamps, más bitácoras de carga y extracción.
11. Calendario, órdenes de trabajo, informes y aceptación de mantenimiento; certificados de calibración y trazabilidad metrológica de básculas.

Solicitar que la respuesta indique, por cada ítem, si existe, unidad responsable/custodio, periodo de retención, formato disponible, si está reservado/confidencial y fundamento legal concreto de cualquier clasificación o inexistencia. Para archivos digitales: pedir bytes originales, nombre, tamaño, hash SHA-256 calculado por el sujeto obligado, firma/certificado, sello de tiempo, zona horaria y cadena de transferencias. Un hash declarado debe poder recalcularse al recibir los bytes.

## 5. Modalidad y corte temporal

La página oficial de producto identifica a Chispazo como sorteo electrónico y publica De las Tres a las 15:00 y Clásico a las 21:00:
https://www.loterianacional.gob.mx/Chispazo/Chispazo

No se extrapolan procedimientos de sorteos tradicionales. El horario publicado es el programado; para cada concurso debe pedirse el timestamp real del cierre SICAL y del inicio/fin de extracción.

Variables candidatas estrictamente:
- Pre-cierre: CS-02 de máquina/báscula y estuche inicialmente confirmado, sólo si su registro y disponibilidad están autenticados antes del cierre.
- En cierre: Sumario SICAL con fecha/hora/número/ventas.
- Post-cierre: pesos individuales, resultado del pesaje, sustitución y estuche final, firmas de participaciones/cancelaciones, carga y extracción, CS-11, Acta, vídeo, Relación de Ganadores y firma electrónica semanal.

## 6. Bytes y cadena de custodia

En esta actualización sólo se consultó la representación web del PDF y páginas HTML oficiales. No se descargaron bytes originales en el entorno, no se verificaron certificados ni firmas criptográficas y no se calculó SHA-256 de las fuentes institucionales. El hash Git del presente documento será un identificador del artefacto de repositorio, no de SGVO-PRO-05.

## 7. Evaluador V265: conclusión acotada

La versión revisada del evaluador separa `planned_sphere_set_id_preclose` de `final_sphere_set_id_postweigh`, exige modalidad Classic 21:00, y requiere campos de fuente y SHA-256 sintácticamente válido. Sin embargo, el código no recupera los bytes de la fuente ni recalcula/compara ese hash; tampoco valida criptográficamente firmas, certificados, sello de tiempo o ledger institucional. No recibe pesos individuales, mapeo RFID esfera-número, orden de extracción y timestamps individuales autenticados. Por ello, la nueva evidencia normativa no habilita una evaluación de sesgo ni una señal de apuesta.

## 8. Protecciones y decisión

- No se modificaron V294 ni el histórico canónico.
- No se escribieron cambios a `main`, no se mergeó ni promovió el PR.
- No se ejecutaron frecuencias, pares, tríos, transiciones ni análisis estadísticos cerrados.
- No se generaron combinaciones.
- Estado: `BLOCKED / RESEARCH_ONLY_NO_EDGE`.
