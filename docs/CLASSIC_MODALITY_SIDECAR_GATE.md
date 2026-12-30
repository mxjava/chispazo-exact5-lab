# Classic-only history gate — modality sidecar

## Why this gate exists
The canonical history schema does not identify the draw slot. A date may contain
more than one contest, so date order or contest parity must never be used to infer
whether a row is **CLASSIC** or **DE_LAS_TRES**. An untyped history cannot support
a certified Classic-only evaluation.

## Sidecar contract
One row per canonical contest, with these exact columns:

- `CONCURSO`: unique positive integer matching the canonical history.
- `SLOT`: exactly `CLASSIC` or `DE_LAS_TRES`.
- `FECHA`: must match the canonical history date for that contest.
- `SCHEDULED_TIME_LOCAL`: verified local scheduled time in HH:MM.
- `SOURCE_URL`, `SOURCE_RECORD_ID`: traceable primary-source locator and record ID.
- `VERIFIED_AT_UTC`: ISO timestamp with timezone.
- `VERIFICATION_STATUS`: exactly `VERIFIED`; inferred/unverified rows fail closed.
- `EVIDENCE_SHA256`: SHA-256 of the retained source evidence artifact.

The validator requires exact one-to-one coverage of every canonical contest.
It rejects missing/extra/duplicate IDs, unknown slots, unverified rows, date
mismatches, invalid timestamps, missing source locators, and malformed hashes.

## Run
```powershell
python -m src.validation.classic_history `
  --history data/history/Chispazo_through_12249.csv `
  --sidecar data/modality/contest_modality.csv `
  --out-history runs/classic_only/history.csv `
  --out-report reports/classic_modality_gate.json
```

Exit code 0 means a derived Classic-only view was emitted. Exit code 2 means
BLOCKED and no derived history is emitted. The canonical history is read-only
and never modified by this command.

## Evidence discipline
Do not populate the sidecar by guessing from weekday, contest number, row order,
or assumed schedule. Every row needs a retained primary-source artifact and its
SHA-256. If the official evidence cannot be retrieved for even one contest,
the full-history gate remains BLOCKED. A partial sidecar is useful for research
but is not a certified complete Classic-only baseline.

## Scope
This module is an isolated guard and does not silently change V266 or any model.
Integrate it into preflight only after the sidecar has been independently
populated and audited. V294 remains frozen. Passing this gate establishes
modality provenance, not predictive edge.
