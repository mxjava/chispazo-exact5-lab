# ORIGEN v0.3 — Evidence Gate and Statistical Evaluation Contract

Status: design specification; NOT implemented, tested, deployed, or institutionally provisioned.
Base commit: `ac379011e59bde1fc687fc2f620f965895f7f8ec`
Scope: research evaluation boundary for Chispazo Clásico. V294, canonical history, existing evidence artifacts, and production eligibility remain untouched.

## 1. Executive decision

The current `evaluate_log_scores()` API is a statistical calculator over caller-supplied values, not an evidence verifier. It accepts caller-supplied score rows, hypothesis-family p-values, protocol status, Boolean gates, and a numeric Exact5 log e-value. It checks syntax and selected numerical constraints, but does not authenticate the origin or completeness of those inputs.

The current CLI additionally omits `exact5_max_log_e_value` when invoking the evaluator, so CLI evaluations cannot satisfy that candidate requirement.

The replacement must make the evidence boundary explicit and fail closed. No caller-supplied Boolean, p-value, protocol label, timestamp string, hash, or e-value is sufficient evidence by itself.

This specification does NOT authorize a predictive-edge claim. The existing provider boundary states that the repository ships no production provider and that inspections remain `BLOCKED_PROVENANCE`. That restriction remains in force until a separately provisioned deployment is independently evidenced.

## 2. Threat model and trust boundaries

Assume an untrusted submitter can:
- create or edit JSON input files and local manifests;
- set every Boolean field to true;
- invent p-values, score rows, target counts, timestamps, and e-values;
- replay old evidence or mix artifacts from different candidates, epochs, modalities, or contests;
- omit failed targets or selectively present favorable observations;
- construct arbitrary Python objects and import public classes;
- control the application process unless a separately protected verifier boundary prevents it.

Do not assume Python dataclasses, frozen objects, private constructors, module naming, hashes supplied by the caller, or a successful unit test provide institutional trust.

Trust anchors, verifier keys, revocation state, trusted time, monotonic anti-rollback state, and custodian identity must be provisioned outside the repository and outside the evidence submitter's control. A verifier's signature is meaningful only if its key is independently pinned and its authority/scope is established.

## 3. Required architecture

### 3.1 Evidence intake

Accept exact original bytes and immutable references for:
- preregistration and complete hypothesis-family definition;
- frozen candidate source commit, configuration, dependencies, runtime and execution command;
- canonical input-history snapshot, cutoff contest ID, row count, modality filter and hashes;
- every scheduled target, including misses, failures, skips, retries and custody exceptions;
- complete normalized PMF or lossless reconstruction material for each target, or the exact preregistered line set if that is the registered experiment;
- pre-close commitment, custodian receipt, trusted timestamp token, and independent storage reference;
- official result source bytes, retrieval metadata, contest identifier, date, modality and five distinct values;
- reconciliation record linking each prediction payload to exactly one official target;
- raw score inputs and deterministic derivation metadata.

Do not infer Classic modality from draw order or an odd/even contest heuristic where an official modality identifier is available.

### 3.2 Independent evidence verifier

The verifier must independently:
1. load trust roots, policy pins, revocation state, clock policy and anti-rollback watermark from protected provider-owned state;
2. verify exact raw bytes, signatures, key authorization, signer roles, trusted timestamps and revocation at the relevant historical and current times;
3. verify custodian independence and the custodian's authority for the exact artifact classes and target scope;
4. verify pre-close receipt against the authoritative close-time interval, including clock uncertainty;
5. verify the official source, contest ID, date, modality and result values;
6. verify per-artifact receipts and the complete target ledger, not just a favorable subset;
7. verify all hashes and cross-artifact links, including candidate, protocol, history cutoff, target, PMF, output, result and score stream;
8. verify the append-only log inclusion and consistency proofs, witness quorum and anti-rollback continuity;
9. reject cross-candidate, cross-epoch, cross-modality, cross-domain and stale/replayed evidence;
10. issue a signed attestation binding the exact canonical evidence manifest and the exact score-input stream digest.

A verifier implementation running in the same untrusted process and using caller-provided roots is not an independent verifier. A production verifier must be deployed as a separately protected service or hardware-backed boundary with authenticated responses and auditable provisioning.

### 3.3 Statistical engine

The statistical engine must not accept caller-provided:
- `gates: dict`;
- `protocol_status` as proof of preregistration;
- `family_p_values` as authoritative statistical results;
- `exact5_max_log_e_value` as an asserted scalar;
- a free-standing array of `p_alt` / `p_null` pairs without authenticated linkage to predictions and outcomes.

Instead, it receives a verifier-signed attestation plus exact score-input bytes. It verifies the attestation signature against an independently provisioned verifier key and recomputes the digest before scoring.

The engine derives:
- per-target log scores from the verified PMF and official result;
- paired log lift against exactly (1/98280) for the uniform five-of-28 null;
- the registered primary statistic;
- the full multiplicity correction from the complete preregistered family and reproducible test statistics;
- the Exact5 anytime e-process/e-value from the preregistered betting rule and the authenticated chronological sequence;
- target count, missing-target count, chronology and exclusions from the complete ledger.

A generic p-value or e-value cannot be reverse-engineered from a final scalar. The preregistration must define the statistic, null, family, betting process, filtration, predictable stake rule, stopping rule and handling of missing/failed targets before outcomes are accessed. The implementation must replay those definitions from the underlying sequence.

### 3.4 Promotion gate

The promotion gate consumes only:
- a valid verifier-signed attestation;
- a recomputed statistical result;
- the matching preregistration and candidate identity;
- a separately authorized independent audit decision.

It must never accept a bare evaluator JSON as proof of edge. Statistical candidacy, external audit, production eligibility and model promotion are distinct states.

## 4. Signed attestation envelope

Illustrative schema (not an issued token and not sufficient without independent trust provisioning):

```json
{
  "schema": "origen.verified-evaluation-evidence.v1",
  "policy_domain": "origen.chispazo.classic.provenance",
  "candidate_commit_sha": "<40-hex>",
  "candidate_config_sha256": "<64-hex>",
  "protocol_sha256": "<64-hex>",
  "history_snapshot_sha256": "<64-hex>",
  "target_ledger_sha256": "<64-hex>",
  "prediction_stream_sha256": "<64-hex>",
  "official_results_sha256": "<64-hex>",
  "score_inputs_sha256": "<64-hex>",
  "custody_receipts_root_sha256": "<64-hex>",
  "modality": "CLASSIC",
  "first_target_id": "<official-id>",
  "last_target_id": "<official-id>",
  "target_count": 100,
  "failure_and_exclusion_count": 0,
  "preclose_verified": true,
  "independent_custody_verified": true,
  "official_source_verified": true,
  "ledger_complete": true,
  "verifier_policy_id": "<provisioned-policy-id>",
  "verifier_version": "<immutable-version>",
  "issued_at_utc": "<trusted-time>",
  "attestation_key_id": "<out-of-band-pinned-key-id>",
  "signature": "<signature-over-canonical-envelope>"
}
```

The Boolean values above are verifier conclusions, not caller assertions. The verifier must sign a canonical envelope and the consumer must validate the signature, key authorization, policy scope, revocation and all referenced exact bytes. The envelope is not an eligibility token until those checks succeed.

The envelope must include a unique attestation ID, evidence epoch ID, candidate ID and schema version in the implementation. These fields are omitted from the illustrative minimum only to keep the example compact.

## 5. State machine

Allowed states:

- `BLOCKED_PROVENANCE`: missing, invalid, unauthenticated, stale, incomplete or mismatched evidence.
- `NO_EDGE_EVIDENCE`: provenance passed but one or more preregistered statistical criteria failed.
- `STATISTICAL_SIGNAL_REQUIRES_EXTERNAL_AUDIT`: provenance passed and the preregistered statistical criteria passed; external audit still pending.
- `EXTERNAL_AUDIT_PASSED`: authorized independent audit completed and bound to the exact candidate/evidence digests.
- `PRODUCTION_ELIGIBILITY_PENDING`: production controls and governance remain outstanding.
- `PROMOTION_AUTHORIZED`: only after a separate authorized promotion decision with auditable identity and scope.

No implicit transitions. In particular:
- `STRUCTURAL_REVIEW_ONLY` never implies authenticated evidence.
- `STRUCTURAL_PRE_CLOSE_ONLY` never implies trusted timestamp or independent custody.
- `STATISTICAL_SIGNAL_REQUIRES_EXTERNAL_AUDIT` never implies `EDGE_SUPPORTED`.
- A provider inspection or synthetic test never implies institutional provisioning.
- A green CI run never implies predictive performance.

## 6. API migration

### 6.1 New public entry point

Proposed conceptual API:

```python
def evaluate_verified_evidence(
    *,
    attestation_bytes: bytes,
    score_input_bytes: bytes,
    preregistration_bytes: bytes,
    verifier_trust: IndependentlyProvisionedVerifierTrust,
) -> EvaluationReport:
    ...
```

This signature is illustrative. The trust object must be loaded from protected deployment configuration, not constructed from fields in the submitted JSON. If verifier trust is unavailable, expired, revoked, rolled back or mismatched, return/raise a fail-closed provenance result.

The verifier trust interface must validate the attestation signature and policy scope, then bind its signed digests to the exact score inputs and preregistration bytes.

### 6.2 Legacy API

Keep the current `evaluate_log_scores` only as an explicitly research-only numerical utility during migration. Rename or wrap it as `evaluate_unverified_score_stream` and make its output unmistakably non-certifying, for example:

- `UNVERIFIED_RESEARCH_STATISTICS_ONLY`
- `edge_certified = false`
- `promotion_authorized = false`

It must not emit `STATISTICAL_SIGNAL_REQUIRES_EXTERNAL_AUDIT`, `EDGE_SUPPORTED`, or any state that downstream systems could interpret as evidence-backed candidacy.

Do not silently change historical outputs. Version the schema and preserve old report interpretation.

### 6.3 CLI

Add a distinct command such as:

```powershell
origen evaluate-unverified --file research-score-input.json
origen evaluate-verified --attestation evidence-attestation.json --scores score-inputs.json --protocol preregistration.json
```

The verified command must fail closed if no independently provisioned verifier trust is available. Do not add a CLI JSON field for arbitrary gates or e-values and call that a fix.

The existing `evaluate` command should be deprecated with a warning and a schema version transition. It must not be presented as verified evaluation.

## 7. Mandatory negative and positive tests

### 7.1 Negative tests

1. All gate booleans true but no signed attestation -> `BLOCKED_PROVENANCE`.
2. Caller supplies p-values but no raw statistic inputs -> reject.
3. Caller supplies `log(20)` but no authenticated betting sequence -> reject.
4. Alter one PMF byte after attestation -> reject digest mismatch.
5. Alter one official result byte -> reject digest mismatch.
6. Change modality CLASSIC to De las Tres -> reject scope mismatch.
7. Reuse attestation for another candidate, config, protocol, epoch or target ledger -> reject.
8. Omit a target, failure, skip or miss from the ledger -> reject completeness check.
9. Duplicate target ID or conflicting official result -> quarantine and reject.
10. Timestamp at or after close, or uncertainty interval crossing close -> reject under preregistered close-time policy.
11. Revoke signer/custodian key or use unauthorized role -> reject.
12. Expired, rolled-back, forked or equivocated transparency checkpoint -> reject.
13. Trust roots supplied in the input JSON -> reject.
14. Construct a Python dataclass manually without valid signed attestation -> reject.
15. Run without independent provider/trust configuration -> `BLOCKED_PROVENANCE`.
16. A stale attestation or nonce replay -> reject.
17. Incomplete hypothesis family -> reject.
18. A statistical failure with valid provenance -> `NO_EDGE_EVIDENCE`, not a provenance failure.

### 7.2 Positive tests

1. A fully synthetic, explicitly test-only provider can exercise the protocol and signature path, but every report must remain marked synthetic and cannot be consumed by production promotion.
2. Exact canonical evidence bytes and valid test signatures pass the test verifier.
3. One-byte tampering fails.
4. Full deterministic score replay matches independently hand-calculated fixtures.
5. The complete preregistered family produces reproducible Holm results.
6. A valid preregistered betting sequence reproduces the e-process and stopping rule.
7. A provenance-valid but statistically null sample returns `NO_EDGE_EVIDENCE`.
8. A provenance-valid statistical candidate returns `STATISTICAL_SIGNAL_REQUIRES_EXTERNAL_AUDIT`, with no certification or promotion flag.

## 8. CLI defect and README corrections

The current CLI's `evaluate` branch does not pass `exact5_max_log_e_value` even though the function accepts it. This is a functional mismatch. Do not fix it by forwarding a caller-declared scalar; the verified path must reconstruct the e-value from the preregistered sequence. The unverified legacy command should explicitly report that no authenticated e-process was evaluated.

The README currently describes `EDGE_SUPPORTED` conditions that do not match the current implementation's `STATISTICAL_SIGNAL_REQUIRES_EXTERNAL_AUDIT` state. It also describes an automatically computed sign test that is not present in the fetched evaluator implementation. Update the README only alongside tests and a versioned output contract. Correct the documentation to state that the old evaluator does not authenticate gates, p-values, score provenance or e-values.

## 9. Rollout plan

Phase 0 — preserve:
- keep V294 frozen;
- keep canonical history and all existing evidence artifacts byte-for-byte unchanged;
- keep current ORIGEN provider default fail-closed;
- no retrospective backfill into prospective targets.

Phase 1 — tests and contract:
- add versioned schemas and negative tests before implementation;
- add deterministic canonicalization fixtures;
- add independent score-replay fixtures;
- add test-only synthetic signer/provider labels that cannot be confused with production.

Phase 2 — verifier service:
- implement provider-owned trust loading, signatures, trusted time, revocation, witness quorum, monotonic anti-rollback and per-artifact custody verification;
- provision roots out-of-band and document dual-control approvals;
- conduct external deployment review and recovery/fork tests.

Phase 3 — statistical replay:
- rebuild score rows from verified PMFs and official outcomes;
- rebuild complete hypothesis-family statistics;
- implement and validate the preregistered anytime e-process;
- ensure missing/failed targets remain in the denominator and ledger.

Phase 4 — operational dry runs:
- identify a genuinely independent custodian and separate result auditor;
- execute at least two complete dry runs with no predictive claims;
- verify close-time, custody, release, official-source reconciliation, storage retention and recovery.

Phase 5 — prospective epoch:
- freeze candidate, code, config, protocol, target stream and stopping rules;
- start only after every readiness checklist item is evidenced;
- collect at least 100 chronological untouched Classic targets under the preregistered protocol;
- do not tune, replace, backfill or reset the epoch after seeing outcomes.

Phase 6 — external audit:
- independent auditor checks exact bytes, custody, statistical replay, multiplicity, e-process, exclusions and complete ledger;
- publish a bounded report with limitations;
- keep production eligibility and promotion as separate governance decisions.

## 10. Acceptance criteria

This migration is complete only when all are true:

- [ ] Unverified evaluator cannot emit a verified-candidate state.
- [ ] Verified evaluator rejects caller-supplied gates, p-values and e-values as authority.
- [ ] Every score is reproducible from authenticated PMF and official outcome bytes.
- [ ] Complete target ledger is independently authenticated and reconciled.
- [ ] Full hypothesis family and multiplicity correction are reconstructed.
- [ ] Anytime e-value is reproduced from a preregistered valid e-process.
- [ ] Verifier attestation is signed by an independently provisioned key.
- [ ] Trust roots, revocation, trusted time, witness quorum and anti-rollback are independently provisioned and tested.
- [ ] Synthetic tests cannot produce production-eligible state.
- [ ] Negative tests 1–18 pass.
- [ ] Positive tests 1–8 pass.
- [ ] README and CLI output schemas accurately distinguish unverified research statistics from verified evidence.
- [ ] Independent deployment and scientific audits pass.
- [ ] V294 and canonical history remain unchanged.

## 11. Explicit non-claims

This document is a design specification only. It does not assert:
- that a production verifier exists;
- that any custodian or official source has been onboarded;
- that any timestamp, signature, ledger or identity has been independently authenticated;
- that ORIGEN has established predictive advantage;
- that any lottery draw can be predicted;
- that a prospective evidence epoch has started.

Current decision remains `BLOCKED_PROVENANCE` until independently provisioned evidence and deployment controls exist.
