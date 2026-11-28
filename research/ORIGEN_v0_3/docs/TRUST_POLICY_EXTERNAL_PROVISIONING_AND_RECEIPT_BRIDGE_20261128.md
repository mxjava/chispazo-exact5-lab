# ORIGEN trust-policy external provisioning and receipt bridge

Status: RESEARCH DESIGN ONLY — NOT PROVISIONED

This document specifies the deployment boundary required before the signed
trust-policy envelope can be treated as institutionally anchored. It records no
real institutional key, HSM, TPM, KMS, trusted clock, external ledger or custody
service. Synthetic keys remain test-only.

## 1. Trust-anchor ceremony (out of band)

1. Generate the Ed25519 policy-root private key in an institution-controlled
   HSM or offline signing environment. The private key must never enter this
   repository, CI, application configuration, a developer workstation, or a
   downloaded policy envelope.
2. Export only the 32-byte public key and assign a stable root key ID. Compute
   its SHA-256 fingerprint in the controlled environment.
3. Have two independently authorized reviewers compare the public-key
   fingerprint through a second authenticated channel. Record the ceremony,
   approvers, key ID, fingerprint, validity start and emergency contacts in a
   signed deployment record.
4. Provision the exact public key bytes, key ID and fingerprint into
   access-controlled deployment configuration separate from the policy
   distribution channel. Prefer an immutable signed deployment artifact,
   hardware-backed configuration, or a reviewed configuration-management
   release. The policy envelope must never be able to replace these pins.
5. On startup, verify the provisioned key bytes against the independently
   approved fingerprint. If the pin, its signature, approver record or
   configuration version cannot be verified, refuse to load a trust policy.

The two-person ceremony and independent channel are required design controls,
not evidence that such a ceremony has occurred.

## 2. Anti-rollback state

The minimum accepted policy sequence must live outside the downloaded envelope
and outside any cache that an attacker can roll back together with the envelope.

Required behavior:

- Store the floor in durable, access-controlled monotonic state (for example,
  a TPM-backed monotonic record or a versioned KMS/configuration record with
  append-only audit history).
- Read the current floor at policy acceptance and again at receipt-verification
  use time.
- Advance the floor atomically only after the new envelope signature, root pin,
  sequence, validity interval and policy contents have been reviewed and
  accepted.
- Reject a sequence below the current floor. Reject missing, corrupt,
  unavailable, restored-from-backup or inconsistent floor state.
- Never lower the floor during routine recovery. A rollback exception requires
  a separate documented two-person break-glass ceremony, a new root/sequence
  decision and an independently auditable event.

The current Python API accepts the minimum sequence from its caller. It
rechecks that value at the receipt bridge, but it cannot prove that the caller
loaded it from authentic monotonic storage. No anti-rollback store is currently
provisioned by this repository.

## 3. Clock and policy validity

The caller-supplied Python clock is not trusted time. Production integration
must define a separately reviewed time source, health/holdover limits,
rollback detection, maximum skew, leap-second handling and failure behavior.
A timestamp token, if used, must be validated as an RFC 3161 token against an
independently pinned TSA certificate chain and policy; a claimed timestamp or
a SHA-256 digest of a token is not validation.

The receipt bridge rechecks the signed policy's issue, not-before and expiry
window at use time. This prevents a previously verified in-memory policy from
being used after expiry, but it does not authenticate the clock.

## 4. Key rotation and revocation

- Publish a new policy envelope signed by the currently pinned root, with a
  strictly increasing sequence.
- Verify the new issuer-key set, validity intervals, revocation flags and
  root signature before atomically advancing the external sequence floor.
- For root rotation, require a separately approved out-of-band new root pin;
  do not trust a root key introduced only by the old or new envelope.
- Define an overlap window, emergency revocation procedure and audit record.
  A revoked key must fail immediately once the signed revocation policy is
  accepted; the deployment must not silently continue with a stale cached
  policy.
- On restart or loss of policy state, reacquire and verify a current envelope
  against the pinned root and monotonic floor. Fail closed if either is
  unavailable.

## 5. Receipt-verification call path

The research bridge is:

1. Load root public key, root key ID, minimum sequence and clock from the
   separately controlled deployment boundary.
2. Call `verify_signed_trust_policy` on exact envelope bytes.
3. Pass the returned `VerifiedTrustPolicy` and the current root pin, key ID,
   sequence floor and verification time to
   `verify_receipt_attestation_with_verified_policy`.
4. The bridge rechecks root fingerprint, root key ID, sequence floor and policy
   validity window, then calls `verify_receipt_attestation` with the verified
   issuer policy.
5. If used through `inspect_independent_provenance_with_policy`, retain the
   root-attestation result for audit but keep overall status
   `BLOCKED_PROVENANCE`.

The root attestation is only one layer. A future independent-provenance
implementation must separately verify, against original bytes and external
trust roots:

- every participant, verifier and custodian signature, including role and
  key-identity separation;
- RFC 3161 token signature, policy, message imprint, serial, TSA chain and
  time validity;
- external ledger inclusion, consistency proofs, witness quorum and
  anti-equivocation;
- source artifact hashes and byte lengths from the acquired originals;
- machine, sphere-set, scale and calibration identities with continuity to the
  exact contest;
- signed Acta, CS-11, weighing strip, CS-02, SICAL closure/sumario and
  official result-mask chain;
- independent custody receipts and immutable transfer history.

A caller-supplied boolean, callback, file path, declared digest or synthetic
fixture is not a substitute for any of these external proofs.

## 6. Fail-closed acceptance matrix

| Condition | Required outcome |
|---|---|
| Root pin missing or fingerprint mismatch | Reject policy |
| Policy signature invalid or root ID mismatch | Reject policy |
| Policy sequence below current external floor | Reject policy |
| Anti-rollback state unavailable or untrusted | Reject policy |
| Policy not-before or expiry window fails | Reject policy |
| Receipt root attestation invalid | Reject receipt |
| Root attestation valid but nested/TSA/ledger/custody evidence absent | BLOCKED_PROVENANCE |
| All external evidence and custody independently verified | Still requires separate prospective/statistical gates |

## 7. Current repository status

- The signed-policy and receipt bridge uses synthetic test keys only.
- The root public key, key ID, minimum sequence and clock still enter through
  caller/deployment arguments; authentic provisioning is not established.
- `verify_independent_provenance` remains fail-closed.
- No RFC 3161, institutional ledger, external witness quorum or authentic
  custody adapter is connected.
- V294 remains frozen; canonical history remains unchanged.
- Production remains `BLOCKED / RESEARCH_ONLY_NO_EDGE`.

This design is not authorization to promote any branch or enable production.

## 8. Deployment-facing raw-envelope entrypoint (research implementation)

The follow-on integration exposes
`inspect_independent_provenance_with_signed_policy`. It accepts the exact
signed policy-envelope bytes plus the caller/deployment root pin, root key ID,
minimum sequence and verification instant. It normalizes the original
caller-supplied timezone once, verifies the exact raw envelope inside the
function, and only then verifies the original receipt with the verifier-created
policy. The deployment-facing function does not accept a prebuilt
`VerifiedTrustPolicy` object.

Before parsing or verifying the policy envelope, the deployment-facing entrypoint now rejects a non-exact-bytes receipt, an empty receipt, or a receipt exceeding `MAX_TRUST_RECEIPT_BYTES`. This avoids spending cryptographic/parser work on an invalid or oversized receipt. The same shared validator is used by the object-taking bridge and public fail-closed gate.

Synthetic adversarial tests cover signed-envelope mutation, wrong root pin,
wrong root key ID, rollback floor, exact raw-envelope input, absence of a
caller-supplied policy-object parameter, and single sampling of a stateful
timezone. The lower-level object-taking function remains available as a
diagnostic primitive.

This closes object substitution at this API boundary; it is not an
institutional trust boundary. The root pin, key ID, sequence floor and clock
remain caller/deployment supplied. The original public
`verify_independent_provenance` boundary remains fail-closed, and successful
inspection remains `BLOCKED_PROVENANCE`. No nested physical signatures,
RFC 3161, external ledger, witness quorum, physical truth, or independent
custody is authenticated by this increment.

## 9. Public independent-provenance gate re-entry

The policy/receipt bridge now invokes the public
`verify_independent_provenance` boundary only after the exact receipt root
attestation succeeds. It passes the same immutable receipt-bytes object and
requires the exact `ProvenanceStatus.BLOCKED_PROVENANCE` enum member. An
unexpected type/value raises a contract error; backend exceptions propagate.
A receipt-signature failure prevents the independent gate from being called.

Four additional synthetic tests cover call ordering and object identity,
short-circuiting on invalid receipt signatures, unexpected gate status, and
backend-error propagation. This is a fail-closed orchestration contract only:
the current public adapter remains unprovisioned and returns BLOCKED. No
authenticated provenance status is added.

## 10. Official institutional source check — SGVO-PRO-05 revision 39

The official Lotería Nacional public PDF for **SGVO-PRO-05, Procedimiento Sorteos Electrónicos**, identifies revision 39 and publication date 20-Mar-2026:

https://loterianacional.gob.mx/Documentos/NormatecaInterna/2014/SUSTANTIVAS/VIGENTES/sgvo_pro_05.pdf

Relevant published procedure details:

- It defines “Firma Electrónica” generically as an algorithm generated to guarantee the veracity and integrity of a document/file (PDF glossary, page 30).
- It describes the participation-file signature being recorded before the draw on removable media and delivered by the Lotería IT representative to the SEGOB inspector for deposit in an OIC-controlled safe (policy 8, PDF page 5).
- It describes checking that the first and last four digits in the electronic-signature record match, and retaining the CD II and printed form with the SEGOB inspector/OIC (activities 18–19, PDF page 19).
- It explicitly maps Chispazo's winner relation and associated basic/result/mask reports in its product matrix (PDF pages 6–7).

A text search of this public procedure found no published **SHA-256**, **RFC 3161**, certificate, or public-key specification. This is a limit of the public document, not proof that Lotería has no internal cryptographic infrastructure. The procedure is a verified institutional process source, but it does **not** provision an independently verifiable trust anchor for this repository.

The PDF was read through the official URL; original binary bytes were not captured in this run and its SHA-256 remains **NOT_CAPTURED**. Do not substitute a synthetic Ed25519 root or infer a public key from the procedure.
