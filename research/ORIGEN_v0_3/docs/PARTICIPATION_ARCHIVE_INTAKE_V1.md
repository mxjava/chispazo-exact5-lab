# Participation archive intake validator — v1

**Status:** IMPLEMENTED AS A NORMALIZED RESEARCH OVERLAY; NO ORIGINAL PARTICIPATION ARCHIVE RECEIVED.

## Purpose and boundary

\`origen.participation_intake\` validates a normalized, read-only CSV designed to receive an official Chispazo participation archive or an aggregate export. It does not claim that Lotería Nacional or its operator uses this schema. It does not convert tickets or multiple plays into five-number lines, infer missing rows, estimate draw probabilities, or certify an edge.

The validator is deliberately downstream of the acquisition requests in V337. The native archive, source hashes, signature, custody receipts, data dictionary and operator's definition of the counting unit must be received and audited first.

## Normalized schema

Template:

\`data/participation-metadata/PARTICIPATION_ARCHIVE_LONG_FORM_TEMPLATE_V1.csv\`

One row represents one Exact5 combination for one official contest:

| Column | Meaning |
|---|---|
| \`contest_id\` | Official contest identifier, preserved as text |
| \`draw_date\` | Local draw date, \`YYYY-MM-DD\` |
| \`modality\` | Normalized \`CLASSIC\` or \`TRES\`; mapping from official source code must be separately documented |
| \`sales_closed_at\` | Time sales closed, with explicit UTC offset |
| \`archive_created_at\` | Time the archive snapshot was generated, with explicit UTC offset |
| \`draw_at\` | Draw time, with explicit UTC offset |
| \`combination\` | Five sorted, distinct numbers, zero-padded: \`01-04-09-14-19\` |
| \`participation_count\` | Nonnegative integer count for this exact five-number line; zero is explicit |
| \`count_unit\` | Must be \`EXACT5_LINE\` |
| \`archive_sha256\` | Lowercase SHA-256 of the original source archive |
| \`source_record_ref\` | Unique pointer to the source row/record |

This schema is a normalization contract only. The official source may require multiple native files, manifests, line-expansion tables or a source-to-normalized crosswalk.

## Required conditions

Each intake CSV is restricted to exactly one official contest and one modality; process historical archives per draw rather than concatenating the entire series into one file. For that one contest and modality, the validator requires:

1. Exactly 98,280 distinct combinations, matching \`C(28,5)\`.
2. One explicit row for every combination, including a count of zero where no participation was recorded.
3. Nonnegative integer counts. Ticket counts, sales totals, prize records and unexpanded multiple plays are not equivalent to \`EXACT5_LINE\`.
4. A consistent contest date, sales-close time, archive creation time, draw time, archive hash and count unit across the draw.
5. Timezone-aware timestamps satisfying \`sales_closed_at <= archive_created_at < draw_at\`, with the draw local date matching \`draw_date\`.
6. Valid source archive SHA-256 text and nonblank, unique source-row references.

Missing combinations are never imputed as zero. Duplicate combinations, missing rows, non-integer counts, ambiguous count units and inconsistent metadata quarantine the draw.

## Run

\`\`\`powershell
$env:PYTHONPATH = '.\\src'
python -m origen.cli validate-participations --file .\\data\\participation-metadata\\received_normalized.csv
\`\`\`

The command reports structural counts and the SHA-256 of the normalized intake CSV. It does not rewrite the source file.

## Evidentiary gate

A \`STRUCTURE_VALID_UNAUTHENTICATED\` result means only that the supplied normalized file meets this schema. It does not prove:
- the native archive is complete or was actually generated before the draw;
- the archive signature, timestamp, receipt or OIC custody is authentic;
- the source operator's count unit means one five-number combination;
- the normalized file correctly expands 6- or 7-number multiple plays;
- the selected numbers are independent of outcomes or suitable as an extraction model.

Before any popularity analysis, preserve native bytes, calculate their hashes, validate the official signature/manifest and custody chain, document the official modality/contest crosswalk, and independently reconcile the count unit and multiple-play expansion. Combination popularity, if established, may inform prize-sharing hypotheses; it does not change the probability that a fair draw selects a particular combination.

No data have been received through this validator. No results, ranks, predictions or V294 changes are authorized.
