# V265 — auditoría de procedencia y búsqueda institucional (ciclo 2026-11-29)

**Clasificación global:** RESEARCH_ONLY_NO_EDGE. Búsqueda negativa de nueva evidencia primaria por concurso; revisión estática del contrato V265 y revalidación de fuentes normativas oficiales.  
**Consulta:** 2026-11-29, hora local America/Mexico_City (sesión de investigación).  
**Rama objetivo:** `research/physical-evidence-20261121`.  
**Alcance:** no se descargaron ni conservaron bytes de documentos oficiales en este ciclo. No se calculó SHA-256 de fuentes externas.

## 1. Fuentes oficiales consultadas

| Organismo | Documento/página | URL | Fecha/revisión visible | Clasificación |
|---|---|---|---|---|
| Lotería Nacional | Normas Sustantivas Vigentes | https://loterianacional.gob.mx/Normateca/Sustantivas?id=2 | Consulta 2026-11-29; SGVO-PRO-05 actualizado 2026-03-20 | Índice oficial |
| Lotería Nacional | SGVO-PRO-05, Procedimiento Sorteos Electrónicos | https://loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf | Emisión octubre 2003; revisión 39; 38 páginas; DN-07 v09 | Documento normativo primario publicado; bytes originales no capturados |
| Lotería Nacional | Chispazo — producto y horarios | https://www.loterianacional.gob.mx/Chispazo/Chispazo | Consulta 2026-11-29; no se muestra revisión | Página oficial de producto/calendario |
| Lotería Nacional | Resultados Chispazo | https://www.loterianacional.gob.mx/Chispazo/Resultados | Consulta 2026-11-29; resultado visible 12402, 2026-11-28 | Índice oficial de resultados, no Acta firmada |
| SEGOB/SIDOF | Reglamento de Sorteos Tradicionales de Lotería Nacional | https://sidof.segob.gob.mx/notas/docFuente/5777789 | Publicación DOF 2026-01-02 | Norma primaria de sorteos tradicionales; excluida de evidencia Chispazo electrónico |
| SEGOB | Dirección General de Juegos y Sorteos | https://juegosysorteos.segob.gob.mx/ | Consulta 2026-11-29 | Portal institucional y ruta de autoridad; no registro de concurso |

La página oficial de producto identifica Chispazo como sorteo electrónico, con De las Tres a las 15:00 y Clásico a las 21:00. La modalidad de cada concurso debe, aun así, probarse con un registro que la identifique expresamente; no se infiere sólo por el número o el orden de resultados.

El Reglamento de Sorteos Tradicionales publicado por SEGOB/SIDOF regula sorteos tradicionales y no se usó para inferir reglas, equipo o custodia de Chispazo. Se excluyen también procedimientos sobre bolas de madera/ábacos y fallas de la Esfera Mayor cuando su ámbito es tradicional.

## 2. Datos operativos que el procedimiento sí define

La revisión 39 de SGVO-PRO-05 establece:
- pesaje de las esferas para cada sorteo;
- Smartballs: 4.25–5.25 g y diferencia máxima de 0.30 g entre la menor y mayor;
- Ping Pong: 2.30–3.00 g y diferencia máxima de 0.15 g;
- si no se cumple el criterio, se selecciona otro estuche y se repite el pesaje;
- la tira se firma y se entrega para anexarse al Acta;
- CS-11 debe cotejar fecha, número de sorteo, número de estuche, esferas contra números anotados y participantes;
- los responsables incluyen Inspector de SEGOB y representantes de Lotería Nacional.

Fuente oficial directa: https://loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf

**Temporalidad:** CS-02/selección inicial del estuche son controles previos; cierre SICAL define el corte; pesaje y eventual sustitución son posteriores al cierre; CS-11 y Acta registran hechos/resultados posteriores. La página de producto sólo da horarios programados (15:00/21:00), no la hora efectiva de cierre ni de extracción de un concurso.

## 3. Resultado de búsqueda de piezas primarias

No se localizó ni adquirió para ningún concurso individual:
- Acta original firmada y anexos;
- CS-11 firmado;
- tira de pesaje con lecturas individuales;
- CS-02 firmado;
- RFID leído con mapeo de tag a máquina/estuche/esfera/número;
- registro de carga y orden de extracción;
- certificados de calibración de básculas;
- órdenes de mantenimiento y aceptación por activo;
- CS-09/CS-12/CS-18 de incidencias y accesos;
- video original continuo, metadatos o constancia de custodia;
- archivo de participaciones/cancelaciones, firma/certificado verificable, sello de tiempo o ledger.

La búsqueda en resultados y páginas institucionales no transforma una mascarilla o tabla web en Acta firmada. No se presentó solicitud de acceso a la información. El portal institucional de SEGOB/DGJyS identifica autoridad y contacto, pero no se obtuvo de allí expediente de Chispazo.

## 4. Auditoría estática del evaluador V265

Archivo revisado en la rama de investigación:
`src/v265/CHISPAZO_V265_PHYSICAL_METADATA_EVALUATOR.py`

Git blob SHA-1 del archivo revisado: `0010b5f07c6cbfcb78201180fbe758d68e61b031` (fingerprint Git; no SHA-256 del archivo).

Comprobaciones:
- V265 exige `planned_sphere_set_id_preclose`, `final_sphere_set_id_postweigh`, `machine_id`, modalidad explícita de 21:00, disponibilidad y timestamps.
- Mantiene el estuche final post-pesaje separado del estuche planeado pre-cierre y no lo introduce en el predictor.
- `validate_source_provenance` comprueba que `source_document` no esté vacío, que `source_url` use HTTP(S) y que `source_sha256` tenga 64 caracteres hexadecimales.
- Esa función **no descarga el documento, no abre los bytes fuente y no calcula ni compara el SHA-256**. Por tanto, el digest es sintácticamente validado, no autenticado.
- Las comprobaciones de timestamps validan formato, zona horaria y orden declarado, pero no verifican una firma de emisor, certificado, sello RFC 3161 ni ledger institucional.
- No se halló en la entrada del evaluador evidencia por esfera con peso, RFID esfera-número, orden de extracción y timestamps individuales verificables.

**Resultado:** V265 sigue siendo un evaluador de investigación condicional a metadatos declarados. No acredita sesgo físico, no permite inferir que un campo existía antes del cierre sólo por su formato y no habilita apuestas. `actionable_for_betting` permanece false y los gates externos de Exact5/custodia no se ingieren ni verifican aquí.

## 5. Bytes, integridad y cadena de custodia

| Pieza | Bytes originales capturados | Hash de fuente | Firma/certificado | Custodia |
|---|---:|---|---|---|
| SGVO-PRO-05 Rev.39 | No | No calculado | No verificada | No obtenida |
| Índice Normateca | No, sólo respuesta web | No calculado | No aplica/verificada | No aplica |
| Página producto/resultados | No, sólo respuesta web | No calculado | No verificada | No aplica |
| Reglamento tradicional SIDOF | No, sólo texto web | No calculado | Publicación oficial, firma digital del DOF no inspeccionada | No aplica a Chispazo |
| CS-11/CS-02/tira/Acta/video/RFID | No obtenidos | No calculado | No verificada | No obtenida |

La descarga binaria del PDF SGVO-PRO-05 falló en esta sesión. Se conserva el enlace oficial, no una copia forense. No se inventan hashes ni se afirma preservación de bytes.

## 6. Bloqueos y decisión

Bloqueos que impiden un análisis reproducible de mecanismo:
1. Sin Acta/CS-11/tira/CS-02 originales por concurso.
2. Sin identidad autenticada de máquina, estuche y esferas.
3. Sin pesos individuales, calibración y orden/timestamps de extracción.
4. Sin archivo original de video ni cadena de custodia.
5. Sin firmas, sellos de tiempo y hashes recalculables sobre bytes adquiridos.
6. Sin prueba externa de que los campos pre-cierre fueron publicados/conocidos antes del cierre.

No se ejecutó análisis estadístico de resultados, frecuencias, pares, tríos ni transiciones. No se modificó V294 ni el histórico canónico. No se escribió a main, no se fusionó ni promovió PR alguno.

**Estado:** `BLOCKED / RESEARCH_ONLY_NO_EDGE`. Todo lo anterior es evidencia normativa/de mecanismo o resultado negativo de búsqueda, no evidencia de sesgo ni ventaja predictiva.
