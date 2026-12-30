# V338 — Participation Crowding and Prize-Sharing Diagnostic

**Observation date:** 30-Dec-2026  
**Status:** PROTOTYPE IMPLEMENTED / SYNTHETIC REGRESSION TESTED IN CI PENDING  
**Classification:** NON-PREDICTIVE PRIZE-SHARING RESEARCH  
**Scope:** Future simple-line selection using only prior, modality-matched participation histories.

## 1. Why this is a separate research objective

Chispazo's draw mechanism chooses five balls from 1–28. Under the uniform null, every simple five-number line has the same chance:

- 5/5: 1 of 98,280 possible draw results.
- Exactly 4/5: 115 of 98,280 possible draw results.

Participation popularity cannot change either probability. It can, however, affect how many other simple lines may win the same prize division if a chosen line matches the result. The regulation says the prize amount assigned to a division is prorated among winning combinations in that division; it also includes rules for reallocating vacant prize divisions. Therefore, participation-frequency data could support a separate **conditional prize-sharing** analysis, not a draw-prediction claim.

The model keeps the two objectives separate. It deliberately does not invent a combined weighted score for 4/5 and 5/5.

## 2. Regulatory evidence crosswalk

The current official Chispazo regulation page identifies its last reform as 7-Mar-2012. Its relevant provisions form a connected chain:

1. Article 3 defines a **participación** as the set/combination of numbers selected by the participant. It defines a **boleto** as the electronic record of the combination and/or printed document embodying the participation.
2. Article 5 states a simple combination is five distinct numbers from 1–28. A six-number multiple selection yields six simple combinations; a seven-number multiple yields 21.
3. Article 7 requires the ticket to contain the numbers forecast by the participant.
4. Article 9, after closing sales, requires the system to generate a file with information corresponding to all participations registered for that draw and assign an electronic integrity signature. The signature is delivered on a storage device to the designated inspector before the ceremony; the device is deposited in a security box to which the OIC has access. The article also requires the complete participation-information file to be deposited in that box.
5. Article 8 says the result recorded in the Article 15 act is official; terminal, telephone, website and result-mask publications are informational. Article 15 requires the act to record the draw background, results and incidents and to be signed by the inspector and designated officials.
6. Articles 12–14 define the prize divisions, proration among winning combinations in the same division, and treatment of vacant higher divisions.

Official source:
https://www.loterianacional.gob.mx/Documentos/Legal/ReglamentoJuegos/Reglamento-Chispazo.pdf

**Data interpretation:** the combination of Articles 3, 5, 7 and 9 makes the pre-draw participation file a strong primary target for number-selection data. The public regulation does not specify the exact file schema, columns, row grain, or whether the current archive is retained for every historical contest. Those details must be established from the original files and data dictionary; do not assume them.

The official product page currently lists Chispazo de las Tres at 15:00 and Chispazo Clásico at 21:00. The regulation itself does not provide a modern stable modality code. Every record must therefore be linked using an official contest identifier and modality field, not contest parity or clock-time inference alone.

## 3. The statistical separation

Let \(\Omega=\binom{\{1,\ldots,28\}}{5}\), so \(|\Omega|=98,280\).

For a fixed simple line \(L\) and a uniform draw \(D\):

\[
P(|L\cap D|=5)=\frac{1}{98,280}
\]

\[
P(|L\cap D|=4)=\frac{\binom{5}{4}\binom{23}{1}}{98,280}
=\frac{115}{98,280}
\]

These probabilities are independent of how popular the line is.

The new model asks a different question: **if a line hits, how many other winning simple lines might share that division?**

### Historical mean line frequencies

For each prior draw, expand every active participation:
- 5 selected numbers -> 1 simple line.
- 6 selected numbers -> 6 simple lines.
- 7 selected numbers -> 21 simple lines.

Count simple lines separately within each draw, then calculate the mean frequency per draw over prior comparable draws. Cancelled, void, refunded and duplicate records must be resolved from the source schema before expansion. Clásico and De las Tres remain separate. Only information available before the target draw may be used.

### 5/5 sharing proxy

If \(f(L)\) is the estimated mean number of other plays of line \(L\) per comparable draw, the plug-in sharing proxy is:

\[
S_5(L)=\frac{1}{1+f(L)}
\]

This estimates conditional division of a 5/5 prize only under the mean-frequency approximation. It is not a probability of drawing the line and is not an exact expected payout.

### 4/5 sharing proxy

For each hypothetical five-number draw \(D\), let \(W_4(D)\) be the expected number of other simple lines that intersect \(D\) in exactly four numbers.

For a four-number subset \(Q\), let \(T(Q)\) be the total expected frequency of all simple lines containing \(Q\). Then:

\[
W_4(D)=\sum_{Q\subset D,\,|Q|=4}T(Q)-5f(D)
\]

The subtraction removes the five counts of the exact 5/5 line \(D\), leaving only lines matching exactly four numbers.

A candidate line \(L\) has 115 possible draw results that give it exactly four hits. The plug-in 4/5 sharing proxy is:

\[
S_4(L)=\frac{1}{115}
\sum_{D:\,|L\cap D|=4}
\frac{1}{1+W_4(D)}
\]

The implementation builds \(W_4(D)\) for all 98,280 possible results using the four-subset identity, then scores candidates using their 115 exact-four outcomes. This avoids a 98,280-by-115-by-115 nested search.

## 3A. Current custodian route for the records request

Lotería Nacional's current public directory identifies:
- Its **Unidad de Transparencia** as the recipient for access requests: `unidad.transparencia@loterianacional.gob.mx`, telephone 55 5482 0000, extensions 4920 and 4925.
- Its current **Órgano Interno de Control en Lotería Nacional** as a named institutional office. The current Committee of Transparency directory lists the OIC holder as a committee member.

Therefore, the participation-file request should be filed through the Plataforma Nacional de Transparencia against **Lotería Nacional**, and explicitly ask the Unidad de Transparencia to search with the current OIC, the draw-operations area, the IT/SICAL custodian and the institutional archive. The request should ask whether the present OIC holds the historical storage device, access log, receipt, electronic-signature manifest and file itself, or whether those records were transferred from the predecessor Pronósticos structure.

The OIC webpage's published email is presented for complaints/denunciations, not as the records-access channel. Do not send the access request to the complaints inbox; use the PNT or the official Unidad de Transparencia.

Current public directories:
- https://www.loterianacional.gob.mx/Transparencia/UnidadTransparencia
- https://www.loterianacional.gob.mx/Transparencia/ComiteTransparencia
- https://www.loterianacional.gob.mx/Home/OrganoInternodeControl

## 4. Prototype implementation

Added:
- `src/origen/participation_crowding.py`
- `tests/test_participation_crowding.py`

Functions:
- `expand_participation()` expands 5/6/7-number plays to 1/6/21 simple lines.
- `estimate_mean_line_frequencies()` normalizes simple-line counts by the number of historical draws, not by the number of tickets.
- `build_exact4_draw_crowding()` computes the expected number of other exact-four winning lines for every possible result.
- `score_candidate_line()` keeps 4/5 and 5/5 sharing proxies separate for a single candidate.
- `rank_candidate_lines()` performs a complete 98,280-line evaluation and returns separate top lists for the two divisions. It does not create a weighted aggregate score.

Synthetic adversarial fixture:
- One popular line has frequency 10 per comparable draw.
- That line's 5/5 and mean 4/5 sharing proxies both become 1/11.
- A disjoint line has both proxies equal to 1.0 in this simplified fixture.
- Both lines retain exactly the same 5/5 and 4/5 draw probabilities.

This synthetic example validates the accounting identity only. It is not evidence about real Chispazo player selections and does not generate today's picks.

## 5. Important limitations and acceptance gates

1. No original participation file, signed pre-draw manifest, OIC receipt or selection-level archive has been acquired yet.
2. The file schema and row grain remain unknown. The code assumes the caller has normalized each active participation and resolved cancellations, voids, refunds and duplicates.
3. Historical mean line frequencies are only a plug-in estimate of future crowding. Future popularity can change with jackpot size, date, outlet, channel, promotions and other factors.
4. The proxy uses reciprocal mean counts. It is not the mean of the reciprocal realized winner count and does not model participation-count variance.
5. Exact payout estimation also needs the prize pool for each division and the regulation's vacancy/reallocation rules for that draw.
6. A candidate with lower predicted crowding has no higher chance of 4/5 or 5/5. It may only have a higher conditional share if it wins.
7. Model selection and hyperparameters must be preregistered. Use time-ordered validation and never train on the target's sealed file or future records.
8. Require a complete, modality-matched participation archive, integrity signatures/custody, official Article 15 results, and a prospective evaluation before using this to make a purchasing recommendation.

## 6. Next research sequence

1. Obtain native participation files plus schemas, signatures, hashes, deposit receipts and OIC custody records.
2. Reconcile every file to official contest ID, date and modality; record gaps instead of silently imputing them.
3. Expand multiple plays to simple lines and reconcile totals against SICAL sales/cancellation records.
4. Build separate historical participation-frequency panels for Clásico and De las Tres.
5. Freeze the temporal validation design before examining the held-out window.
6. Compare the 5/5 and 4/5 sharing proxies against realized co-winner counts and prize distributions in later, untouched contests.
7. Keep win probability, conditional prize sharing and expected payout as three distinct quantities.

**Status at creation:** model prototype and synthetic tests committed; no primary participation data acquired; no real candidate ranking produced; no odds advantage or payout advantage demonstrated.
