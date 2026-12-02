# ORIGEN v0.3 — institutional provider runtime and recovery acceptance v1

**Disposition: CONTRACT / ACCEPTANCE PLAN ONLY — NOT DEPLOYED.** This document closes a deployment-readiness specification gap around workload identity, immutable runtime provenance, disaster recovery, and anti-rollback/fork acceptance. It does not claim that an institutional provider, identity authority, HSM, clock, revocation service, witness network, or external CAS exists.

This document supplements TRUST_ANCHOR_PROVISIONING_AND_ANTI_ROLLBACK_V1.md. It does not replace its root-key ceremony, policy-floor, time, revocation, or cryptographic verification requirements.

## 1. Threat model and trust boundaries

### Protected assets

- Institution-authorized root, TSA, log, registry, and witness trust anchors.
- Monotonic policy sequence and exact accepted policy-envelope digest.
- Authenticated clock high-water mark, clock source identity, uncertainty, and lease.
- Revocation snapshots and their freshness/version.
- Physical-trust-context generation and digest.
- External ledger checkpoint, tree size/root, registry sequence/digest, and witness quorum state.
- All pending/consumed policy, custody, nested-bundle, and receipt timestamp nonces.
- Immutable deployment image identity and audit trail of every state transition.

### Adversary capabilities in scope

1. **Evidence submitter:** controls every request, submitted byte, claimed timestamp, contest/modality field, digest, URL, and retry. May replay, reorder, omit, substitute, or delay evidence.
2. **Compromised application workload:** can invoke the provider API using the application's service identity and submit arbitrary API parameters, but must not provision/replace roots, lower sequence floors, alter clock/revocation state, rewrite provider storage, or restore an older snapshot.
3. **Untrusted build or deployment input:** can propose a branch, artifact, container tag, environment variable, command-line option, or configuration file. None is a trust anchor.
4. **Storage/operations fault or privileged rollback attempt:** can cause crash, partial write, stale replica, backup restore, snapshot replay, or two divergent provider instances. The design must detect or prevent acknowledged-state loss and split-brain acceptance.
5. **Network or dependency failure:** can delay or suppress clock, revocation, witness, registry, or storage responses. Unknown, stale, incomplete, or inconsistent security state must fail closed.

The design does not assume that a Python object, private function, repository file, CI secret, container tag, local SQLite database, environment variable, or caller-supplied digest is an independently trusted capability.

### Explicitly out of scope

Compromise of every independent trust authority and every independent witness simultaneously, or physical coercion of all custodians, cannot be solved by application code. Such incidents require an institutional incident-response and re-provisioning ceremony; they must not be silently repaired by resetting local state.

## 2. Deployment identity and immutable image acceptance

The deployment must bind four different identities; they must not be conflated:

| Identity | Required proof | Authority |
|---|---|---|
| Release artifact | Immutable OCI image digest, signed build provenance, SBOM, source commit/tree and reproducible build record where supported | Independent release/build authority |
| Running workload | Runtime attestation or platform-issued workload identity bound to deployed image digest and deployment ID | Platform identity authority |
| Provider service | Separate service identity, mutually authenticated transport, audience-restricted authorization and key rotation/revocation | Provider operator / institutional IAM |
| Provisioning authority | Two-person approval record for trust anchors, policy domain, sequence floor, clock/revocation sources and recovery policy | Institution trust authority |

Minimum controls:

- Deploy by immutable image digest, never a mutable tag. Verify image signature and provenance before admission and again through the platform runtime-attestation path.
- Signed provenance must bind repository, source commit, build workflow identity, builder identity, image digest, dependency/SBOM digest, and approval record. A successful repository CI run alone is not image provenance.
- The running workload must authenticate to the provider using a short-lived, audience-restricted workload credential (for example, SPIFFE-compatible mTLS or an equivalent platform identity). The provider validates issuer, subject, audience, deployment ID, image/workload binding, expiry, and revocation.
- The provider must have its own distinct service identity. Application identity must not impersonate provider administration, change trust anchors, lower monotonic floors, alter witness configuration, or invoke backup-restore administration.
- Separate least-privilege roles for release signing, deployment approval, trust-anchor provisioning, provider operation, backup restoration, and independent witness administration. No single role may approve and execute a root replacement or historical-state rollback.
- Bootstrap implementation is part of the reviewed immutable image/package. It must not load trust configuration or provider code from request data, repository-controlled runtime files, environment variables, command-line arguments, CI variables, or downloaded policy/receipt content.
- Every startup verifies deployment ID, image digest, provider endpoint identity, trust-configuration digest, and durable state generation against independently provisioned state. Unknown or mismatched values stop startup and keep public APIs blocked.

**Required deployment evidence:** signed image digest/provenance; SBOM digest; deployment admission and runtime-attestation record; workload and provider identity certificates/claims; authorization policy; key-rotation/revocation evidence; two-person provisioning record; and immutable audit references for each approval.

## 3. Authenticated time and revocation freshness

The provider—not the application caller—must obtain and authenticate the current clock sample and revocation state.

- The clock sample must be signed by a separately provisioned clock authority and bind deployment ID, source ID, key ID, sample ID, UTC time, uncertainty, issue time, expiry/lease, and monotonic sample sequence.
- The provider rejects an expired lease, source identity change without approved rotation, sequence rollback, time regression, excessive uncertainty, malformed signature, or disagreement between required independent sources.
- Every policy, receipt, TSA token, and certificate decision uses the complete uncertainty interval, not only the midpoint. The interval must fit the relevant signed policy, issuer-key, TSA authority, certificate, and Classic-close bounds.
- Revocation evidence must be authenticated and versioned. Record source, issuer, serial/key identity, status, thisUpdate/nextUpdate (or equivalent freshness fields), retrieval/observation time, and evidence digest.
- Define a policy-specific maximum age for OCSP/CRL and witness/registry status. Missing, stale, unknown, contradictory, or unavailable revocation evidence blocks acceptance; network failure is never equivalent to “not revoked”.
- Historical verification retains the evidence needed to validate key and revocation status at the signed event time. A current “good” response must not silently replace required historical revocation evidence.

**Required deployment evidence:** real signed clock samples and key chain; source synchronization/uncertainty telemetry; freshness policy; real OCSP/CRL material and validation records; key-rotation and emergency-revocation drills; and negative test logs showing stale/unknown/revoked evidence is rejected before durable state changes.

## 4. Linearizable provider transaction and V3 verification boundary

The production provider must implement the existing DeploymentTrustProvider contract with a single authoritative transaction/consensus boundary. Application-side structural preflight is not cryptographic acceptance.

Within one linearizable transaction, the provider must:

1. Authenticate workload identity and read one internally consistent provider snapshot.
2. Recompute the trust-configuration digest from provider-owned configuration; verify exact signed policy-envelope bytes against the provisioned root, fixed domain, deployment ID and monotonic floor.
3. Verify exact receipt bytes and issuer authorization, including historical key validity and revocation requirements.
4. Authenticate the provider-owned clock sample and derive the complete earliest/latest uncertainty interval.
5. Cryptographically verify both exact CMS/DER RFC 3161 token byte strings, TSA paths, policy OID, imprint, nonce, accuracy interval, certificate validity and required historical/current revocation evidence.
6. Verify exact V3 receipt-inclusive append leaf, parent V2 binding, inclusion proof, new checkpoint, RFC 6962 consistency proof, log identity/key, signed witness registry, every witness statement, witness identities and quorum.
7. Recompute every digest from exact bytes received. Never trust caller-computed digests or an application's earlier “verified” result as a substitute.
8. Validate policy, custody, nested-bundle and receipt nonces against the provider's globally unique one-use journal. Bind all four nonce roles to the exact challenge and operation.
9. Compare expected state generation, policy sequence/digest, trusted-time watermark, physical-context generation/digest, ledger checkpoint/tree size, witness registry sequence/digest, and nonce state.
10. Atomically persist new policy/time/evidence watermarks and consume all four nonces, or make no durable change. A commit receipt binds exact policy, receipt, V3 append and resulting state generation.

The provider returns a conflict/rejection without side effects for any failed check. A crash at any point must recover to either the complete prior state or the complete committed state—never a partially advanced mixture. Exact retries may return an idempotent receipt only when exact operation bytes and original durable commit receipt match.

If underlying storage and witness systems cannot participate in one atomic transaction, the provider must implement and independently verify a documented consensus/commit protocol with durable intent, quorum acknowledgement, recovery state machine and proof that a success response is never returned before external checkpoint/witness commitment is durable. A best-effort sequence of independent writes is not equivalent to atomic CAS.

**Required deployment evidence:** provider implementation and threat-model review; real integration tests against the actual service; transaction/consensus design; signed commit receipts; concurrent race tests; fault-injection/restart logs; and exact V3 cryptographic verification traces. A synthetic provider test suite is not production acceptance.

## 5. Storage durability, backup, restore, anti-rollback and anti-fork

A local SQLite journal may be used as a research persistence primitive, but it is not the institutional state authority. The production provider needs a durable, access-controlled, quorum-backed store with a documented consistency model.

Minimum requirements:

- A successful CAS acknowledgement must survive loss of any one declared failure domain. State the actual replication/quorum model, durability guarantee, RPO, RTO, retention, and tested failure assumptions.
- Authoritative state includes policy floor/digest, state generation, clock high-water mark, revocation snapshot/version, physical-context identity, ledger/witness watermarks, nonce journal and durable operation receipts.
- Backups are encrypted, authenticated, immutable/WORM or equivalently protected, stored in a separate administrative/security domain, and have signed manifests binding deployment ID, backend identity, state generation, policy floor/digest, time watermark, ledger checkpoint/tree size, registry sequence/digest, nonce-journal root/digest, snapshot time, and backup object digests.
- Backup signing/encryption keys and restore authorization are controlled separately from the live provider and application workload. Restore requires two-person approval and an auditable ticket.
- A restore compares the backup manifest with an independently maintained monotonic anchor and latest independently witnessed checkpoint before the restored service can accept writes. If the backup is older, forked, unverifiable, or cannot prove continuity, it remains read-only/blocked.
- Never lower a generation, sequence, clock watermark, checkpoint, registry version, or nonce-consumption state to make a restore succeed. Never create a new genesis from a submitted manifest or local database.
- A replacement region/provider proves continuity from the last externally witnessed checkpoint and uses a new provider epoch/identity where required. Two restored copies must not both be able to advance the same deployment lineage.
- Replication, failover and disaster recovery are tested for split-brain. A stale replica must not serve an authoritative snapshot or accept a CAS.
- Monitor and retain signed audit events for startup, identity changes, root/policy rotation, revocation updates, CAS commits/conflicts, backup creation, restore approval, restore result, witness lag and incident recovery.

**Required deployment evidence:** architecture and consistency model; quorum and failure-domain map; signed backup manifests; independent monotonic-anchor/witness records; successful restore drill; negative stale-restore and fork drills; proof that the old provider is fenced after failover; and retention/access-control audit.

## 6. External acceptance matrix

No item below can be marked PASS using mocks, repository CI, synthetic roots, local files, or a provider object injected by a test.

| ID | Adversarial acceptance test | Required observation |
|---|---|---|
| DEP-01 | Deploy an unsigned image, mutable tag, wrong digest, or mismatched provenance | Admission/startup rejects; no provider session or state change |
| DEP-02 | Call provider with unauthorized workload identity, wrong audience, expired credential, or revoked identity | Authentication rejects before snapshot/CAS |
| DEP-03 | Attempt to override root, key ID, domain, policy floor, time, revocation map, backend ID, or provider endpoint through request/env/CLI/repository data | Inputs are ignored or rejected; provider-owned values remain unchanged |
| DEP-04 | Replace root/configuration without dual-control ceremony or attempt same-sequence/different-digest policy | Provider rejects; anchor/floor/generation unchanged |
| DEP-05 | Replay an old, expired, regressed, excessive-uncertainty or wrong-source clock sample | Provider rejects before CAS |
| DEP-06 | Supply revoked, unknown, stale, contradictory, or unavailable OCSP/CRL evidence | Provider rejects; “unknown” is never treated as “good” |
| DEP-07 | Alter one byte in policy, receipt, either CMS token, V3 leaf, inclusion/consistency proof, registry or witness statement while retaining submitted digests | Exact-byte verification rejects; no watermark or nonce change |
| DEP-08 | Reuse any of the four nonce values across challenge IDs, roles, deployments or concurrent requests | Global uniqueness rejects; no partial CAS or second durable challenge |
| DEP-09 | Race two valid CAS operations from the same state generation | At most one transition advances; loser conflicts or exact-byte idempotent replay is proven |
| DEP-10 | Crash between each verification/commit boundary and restart | State is exactly prior or fully committed; no partial nonce/watermark transition |
| DEP-11 | Restore a backup older than the independent monotonic/witness anchor | Provider stays blocked/read-only; no sequence, generation, checkpoint or nonce rollback |
| DEP-12 | Start two copies from one snapshot and attempt divergent writes | Independent witness/consensus detects or fences the fork before either fork can be accepted as authoritative |
| DEP-13 | Fail over to a stale replica or remove clock/revocation/witness connectivity | No stale authoritative read; fail closed without acknowledging a new commit |
| DEP-14 | Rotate workload/provider/root/TSA/log/registry keys, then revoke the old key | Approved transition succeeds; unauthorized or revoked use fails; historical verification remains reproducible |

For every test, preserve exact request bytes, authenticated identities, provider build/image digest, initial and final state manifests, signed response/commit receipt, audit events, witness proofs, timestamps and independent observer sign-off. Record positive controls and negative outcomes. A test passes only if all protected state is unchanged after a rejected operation.

## 7. Responsible parties and deliverables

| Responsible party | Must supply / attest | Must not control alone |
|---|---|---|
| Institutional trust authority | Root/TSA/log/registry authority, policy domain, key roles, sequence floor and dual-control ceremony | Application release or evidence submission |
| Platform/release authority | Signed immutable image, provenance, SBOM, admission/runtime attestation | Root keys, provider state, witness quorum |
| Provider operator | Service identity, CAS implementation, storage consistency, audit, backup and restore evidence | Independent root approval and independent witness |
| Clock/PKI operators | Authenticated clock source, uncertainty/lease and revocation freshness evidence | Application acceptance decisions |
| Independent log/witness operators | Checkpoint signatures, consistency/inclusion evidence, gossip/fork monitoring | Provider-only state reset |
| Independent custodian | Physical originals, acquisition chain, pre-close receipt and independent retention | Candidate generation or model tuning |
| Independent assessor | Witnessed acceptance execution, evidence packet review and signed pass/fail report | Implementation or sole provisioning authority |

The repository owner or application developer cannot self-certify institutional independence by adding a file, changing the bootstrap module, or signing their own deployment record.

## 8. Go/no-go rule and evidence packet

The provider remains unavailable to public provenance APIs until an independent assessor accepts all DEP-01 through DEP-14 against the deployed provider and signs one evidence packet containing:

1. Deployment ID, provider endpoint identity, immutable image digest, source commit/tree, signed provenance and SBOM.
2. Workload/provider identity chains, authorization policy and runtime attestation.
3. Two-person root/TSA/log/registry provisioning and rotation records.
4. Authenticated clock samples, uncertainty policy and revocation-freshness evidence.
5. Provider transaction/consensus design and independent security review.
6. Signed CAS receipts and exact V3 verification traces.
7. Initial/final state manifests for every positive and negative test.
8. Backup/restore, stale-snapshot, split-brain and failover drill evidence.
9. Independent witness signatures, checkpoint consistency and fork-monitoring records.
10. Assessor identity, independence declaration, signed test report, exceptions and remediation record.

Any missing artifact, failed test, untrusted identity, stale dependency, unresolved fork, unexplained state-generation gap, or unverifiable restore keeps the provider blocked. No manual override, local database repair, synthetic fixture, repository change, or successful unit-test count can waive this rule.

This provider acceptance is necessary but not sufficient for scientific eligibility. Authentic physical originals and independent per-draw custody remain separately required. EDGE_SUPPORTED still requires at least 100 intact chronological Classic prospective draws, a preregistered protocol, positive lift, Holm-adjusted p < 0.05, Exact5 anytime e-value >= 20, two sealed pre-close outputs, clean hashes, and independent custody/review.

## 9. Current verified status

- Repository bootstrap deployment_trust_provider_bootstrap.py returns None.
- The current provider module defines an application-facing protocol and research-only structural preflight; it does not ship an institutional provider implementation.
- The existing trust-anchor provisioning document explicitly marks the root/provider design as not deployed.
- No institution-controlled workload identity, provider identity, authenticated clock, revocation service, quorum CAS, independent monotonic anchor, backup/restore authority, or witness service has been authenticated in this repository.
- No external DEP-01 through DEP-14 execution is claimed.

Therefore this document is a deployment contract only. Production remains BLOCKED / RESEARCH_ONLY_NO_EDGE; no main write, merge, promotion, model change, threshold change, V294 change, challenger change, or canonical-history modification is authorized.
