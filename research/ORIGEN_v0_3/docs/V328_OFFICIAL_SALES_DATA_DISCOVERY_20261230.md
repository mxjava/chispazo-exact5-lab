# V328 — Official open-data sales-source discovery

**Observation date:** 2026-12-30  
**Status:** FIRST-PARTY CATALOGUE PATHS LOCATED; CHISPAZO-LEVEL SALES DATA NOT YET EXTRACTED  
**Classification:** SOURCE DISCOVERY — NO TICKET-LEVEL DATA, NO POPULARITY CLAIM, NO PREDICTIVE CLAIM

## 1. New first-party discovery

Lotería Nacional's official Datos Abiertos catalogue lists distinct datasets/pages named:
- “Venta de participaciones en Sorteos y Concursos”
- “Ingresos por Ventas”
- “Ganadores de los Sorteos de Lotería Nacional”
- “Estructura de Premiación productos electrónicos”
- “Números Ganadores”

Catalogue URL:
https://loterianacional.gob.mx/DatosAbiertos/DatosAbiertos

The catalogue links the first two to:
- https://loterianacional.gob.mx/DatosAbiertos/VentasSorteos
- https://loterianacional.gob.mx/DatosAbiertos/IngresosVentas

The web retrieval interface returned an inaccessible-page error for both destination pages. This means their schemas, downloadable files, coverage, granularity and refresh cadence have **not** been inspected. Do not claim that a Chispazo sales-by-contest dataset is available until the actual file and fields are fetched and validated.

## 2. Official accounting boundary

Lotería Nacional's 2026 third-quarter financial notes report:
- Electronic-segment sales: $10,264,000,271 through 2026-09-30.
- Within that, “Numéricos”: $8,298,746,211.
- “Deportivos”: $1,575,739,935.
- “Rápidos”: $389,674,400.

Source:
https://www.loterianacional.gob.mx/Documentos/datosAbiertos/ArmonizacionContable/Notas_Estados_Financieros_2026_3_t.pdf#page=11

These are institutional segment-level aggregates, not Chispazo-specific sales, not Classic-only sales, and not ticket/line counts. They cannot be used as a denominator for any Chispazo contest.

The official Chispazo product page states that prize funds depend on accumulated sales, that a simple 5-number combination costs $10, and that 6-number and 7-number multiple plays correspond to 6 and 21 simple combinations respectively ($60 and $210). This is relevant to the data dictionary: a “participation”, “ticket”, “combination”, “line” and “simple combination equivalent” may be different units.

Product page:
https://loterianacional.gob.mx/Chispazo/Chispazo

## 3. Acquisition sequence

1. Recover the HTML and all linked resources from the official Venta de participaciones page.
2. Enumerate every downloadable asset, file name, period, schema and update date.
3. Determine whether data is by product, game, draw, modality, date, sales channel or geographic office.
4. Recover the Ingresos por Ventas resources and reconcile them with audited/official financial statements without assuming equivalent units.
5. Check whether the Ganadores and Estructura de Premiación datasets expose definitions and denominators for published winner counts.
6. If the open-data resources are only annual/segment-level, use them only for aggregate context and prepare a precise PNT request for contest/modality-level paid participation counts and sales.
7. Preserve original bytes, response headers, byte length, SHA-256, schema and retrieval timestamp before parsing any downloadable file.

## 4. Required distinctions for any eventual Chispazo dataset

Do not conflate:
- cash sales versus gross accounting revenue;
- a ticket/receipt versus an individual 5-number simple line;
- a 6-number multiple play (6 simple combinations) versus one ticket;
- a 7-number multiple play (21 simple combinations) versus one ticket;
- total Chispazo sales versus Classic-only sales;
- paid entries versus free/promotional/void/refunded entries;
- winning entries versus unique winners/people;
- daily mask prize-tier counts versus participation volume.

A valid denominator should be defined per contest and modality and should reconcile with the price schedule, treatment of multiple plays, refunds/voids and sales close.

## 5. Decision

**V328 decision: A PROMISING OFFICIAL DATASET DISCOVERY PATH EXISTS, BUT NO CHISPAZO-SPECIFIC SALES DENOMINATOR HAS BEEN VERIFIED.**

The new catalogue paths justify a focused extraction attempt before submitting a broad information request. No sales data, ticket-level selection data, player preference data or Chispazo-specific revenue figure has been acquired in this work.

## 6. Non-interference

Documentation-only research branch. No changes to main, canonical history, V294, PR #240, or the previously committed V326/V327 files. No official request submitted. No tests claimed.
