# V265 — control de versiones de firmas y cronología real del Clásico
**Fecha de consulta:** 2026-11-29  
**Clasificación:** evidencia normativa primaria publicada + auditoría estática derivada del evaluador.  
**Estado:** BLOCKED / RESEARCH_ONLY_NO_EDGE.  
**Modalidad objetivo:** Chispazo Clásico electrónico, cierre programado 21:00. No se extrapolan procedimientos de sorteos tradicionales.

## 1. Hallazgo nuevo A — la firma de participaciones/cancelaciones puede cambiar después de sorteos nocturnos ya celebrados

**Fuente oficial:** Lotería Nacional, SGVO-PRO-05, revisión 39, DN-07 v09, 38 páginas, publicación visible 20-03-2026.  
Índice: https://comercializadores.loterianacional.gob.mx/Normateca/Sustantivas?id=2  
PDF oficial vigente: https://loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf

**Evidencia localizada en Anexo 1, páginas 34–35 (PDF):**
- Política 1: inmediatamente después de cada cierre automático, el prestador SICAL genera y envía a Lotería Nacional una firma electrónica por cada archivo de participaciones de ventas y la aloja en servidores determinados por LN.
- Política 2: el personal de LN descomprime archivos de participaciones/cancelaciones, verifica que no estén dañados y que tengan la firma electrónica correspondiente; después los carga al sistema Selección de Ganadores.
- Actividad 1.1: comprueba estado “Cerrado”.
- Actividades 1.2–1.3: recibe firmas y las copia a la carpeta del sorteo.
- Actividades 1.9–1.11: compara ventas y trata diferencias.
- **Nota 2 para sorteos nocturnos:** si cambia la firma electrónica de algunos sorteos ya realizados, se informa al representante de la Dirección General para que lo anote en el segundo formato impreso de firmas electrónicas y se informe al OIC.

**Interpretación estricta:** la firma se genera inmediatamente después del cierre, pero el propio procedimiento contempla que, durante el procesamiento de los sorteos nocturnos, pueda cambiar la firma electrónica asociada a sorteos ya celebrados. No se afirma que haya ocurrido en un concurso específico. Es un control normativo de versionado/reemisión que exige recuperar todas las versiones, no sólo el último CD o formato.

**Solicitud documental nueva:** para cada concurso Clásico, pedir:
1. firma electrónica y archivo de participaciones/cancelaciones iniciales emitidos después del cierre;
2. cada reemisión o cambio posterior, con fecha/hora, motivo, archivo asociado, firma anterior y nueva;
3. formato I y II de Firmas Electrónicas, anotaciones al OIC y evidencia de entrega;
4. logs del PSICAL/SICAL y servidor que permitan enlazar versiones con concurso y archivo;
5. recibos de depósito y acceso/extracción de caja de seguridad.

La mera coincidencia de cuatro dígitos iniciales/finales del formato impreso (actividad 18.2) no reemplaza la validación criptográfica completa de los bytes y del certificado.

## 2. Hallazgo nuevo B — el horario 21:00 no es el timestamp efectivo de la extracción

La política 9 fija el cierre automático nocturno a las 21:00, sujeto a modificación formal autorizada. La política 10 fija cita de inspector a las 21:00, tolerancia hasta 21:05 y límite de atención hasta las 22:00; si no llega, se contacta al área de Inspección y Vigilancia de SEGOB para enviar suplente.

Por tanto, para un sorteo individual se deben distinguir:
- hora programada de cierre: 21:00;
- timestamp real del Sumario SICAL (fecha, hora, estado Cerrado);
- hora real de llegada/identificación del inspector titular o suplente;
- inicio y fin del pesaje;
- inicio y fin de la extracción/transmisión;
- hora de captura y doble captura de CS-11;
- hora de cierre de acta y firma.

No se debe asignar 21:00 como hora de extracción si sólo se dispone del calendario. La tolerancia normativa no demuestra retraso; establece el procedimiento si ocurre.

## 3. Hallazgo nuevo C — CS-09 y Acta: umbral explícito de registro

El glosario define “Suceso” como hecho fuera del procedimiento que puede afectar o no el resultado. Cuando afecte los resultados, se registra tanto en el Acta como en la Bitácora de Concursos y Sorteos CS-09 como incidencia. La política 14 también exige asentar en el Acta las incidencias que sean hechos fuera del procedimiento y afecten resultados.

**Solicitud:** no pedir sólo “incidencias”; pedir CS-09, Acta, correos de notificación/corrección y la clasificación institucional de sucesos que no afectaron el resultado. Un CS-18 es una comunicación de riesgo preventivo y no equivale a una incidencia material ocurrida.

## 4. Relación temporal de firmas con el cierre

| Registro | Momento establecido por procedimiento | ¿Pre-cierre para Clásico 21:00? |
|---|---|---|
| CS-02, equipo y báscula | Antes de cada sorteo | Sí, si está firmado/fechado y disponible |
| Confirmación inicial del estuche | Antes del cierre, actividad 3.1 | Sí, sólo como estuche planeado |
| Sumario SICAL Cerrado | Al cierre automático | No antes del cierre |
| Firma inicial de participaciones/cancelaciones | Inmediatamente después del cierre | No |
| Verificación/carga de archivos y comparación de ventas | Después del cierre, en paralelo con ceremonia | No |
| Reemisión de firma para sorteos nocturnos ya celebrados | Puede ocurrir durante proceso nocturno | No; debe conservarse como versión posterior |
| Pesaje y estuche final | Después del cierre | No |
| CS-11 / captura doble / cotejo SICAL vs Selección de Ganadores | Después de la extracción | No |
| Acta / CS-09 | Después del evento | No |
| Firma de Relación de Ganadores y DVD semanal | Posterior al sorteo / semanal | No |
| MJF y formato de firma | Después del cierre de las 21:00 | No; archivo de auditoría posterior |

No se usa el estado de firma como predictor de números. Su función es asegurar integridad y reconstrucción de participaciones y resultados.

## 5. Revisión de V265: campos que faltan para esta nueva evidencia

Se inspeccionó el archivo `src/v265/CHISPAZO_V265_PHYSICAL_METADATA_EVALUATOR.py` de la rama de investigación. Git blob SHA-1: `0010b5f07c6cbfcb78201180fbe758d68e61b031`.

V265 requiere `source_document`, `source_url` y `source_sha256`; el código comprueba el formato del digest, pero no descarga bytes, no calcula el digest ni verifica la firma/certificado. No modela versiones de firma o reemisiones nocturnas. Tampoco valida los eventos de custodia del CD/caja de seguridad.

**Campos de procedencia recomendados para un futuro registro (no son datos observados):**
- `contest_id`, `modality=CHISPAZO_CLASICO`, `scheduled_close_local`, `actual_close_timestamp`;
- `file_role=PARTICIPATIONS_CANCELATIONS`;
- `signature_version`, `supersedes_signature_version`, `generated_at`, `received_at`, `verified_at`;
- `payload_filename`, `payload_size_bytes`, `payload_sha256_recomputed`;
- `signature_algorithm`, `certificate_subject`, `certificate_serial`, `certificate_chain_validation`, `signature_validation_result`;
- `reissue_reason`, `oic_notification_timestamp`, `custody_event_id`, `deposit_timestamp`, `custodian`, `access_log_ref`.

Estos campos deben poblarse únicamente a partir de bytes originales y registros institucionales autenticables. No se ha añadido ninguno a los datos de concurso ni al predictor.

## 6. Adquisición y custodia: estado real

- El PDF de SGVO-PRO-05 se inspeccionó mediante su representación web oficial; descarga binaria desde el entorno falló por resolución DNS. No se conservaron bytes PDF ni se calculó SHA-256.
- No se obtuvieron archivos originales de participaciones/cancelaciones, firmas, CD/DVD, MJF, CS-09, CS-02, CS-11, tiras, Actas, videos o registros RFID por concurso.
- No se presentó solicitud de transparencia.
- Unidad de Transparencia publicada por Lotería Nacional: https://www.loterianacional.gob.mx/Transparencia/UnidadTransparencia
- Portal de solicitudes: https://www.loterianacional.gob.mx/Transparencia/SolicitudesAccesoInformacion
- Correo institucional publicado: unidad.transparencia@loterianacional.gob.mx. No se envió correo.

## 7. Consecuencia para el objetivo

Esta evidencia mejora el modelo de custodia y la cronología, pero no aporta una variable física autenticada ni resultado por esfera. No hay base para inferir sesgo o ventaja predictiva. No se ejecutaron pruebas estadísticas ni análisis cerrados.

## 8. Protecciones

V294 permanece congelado. No se modifica `data/history/Chispazo_through_12249.csv`. Sin escritura a `main`, merge o promoción. No se generan combinaciones. Estado `BLOCKED / RESEARCH_ONLY_NO_EDGE`.
