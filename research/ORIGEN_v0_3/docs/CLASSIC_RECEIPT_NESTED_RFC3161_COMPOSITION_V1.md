# Classic receipt + nested RFC 3161 composition V1

**Classification:** RESEARCH ONLY / FAIL CLOSED. This increment composes existing V3 policy verification, root receipt attestation, exact receipt-to-manifest binding, the nested-signature RFC 3161 sidecar, and the public independent-provenance kill switch. It does not implement a provider CAS or enable production.

## Verification order

1. Bound and parse the exact canonical receipt bytes and physical-manifest bytes.
2. Verify the exact signed V3 policy envelope against the caller-supplied root pin, root key ID, CLASSIC policy domain, minimum sequence and verification instant.
3. Verify the receipt's Ed25519 attestation against the `TrustPolicy` created from that same verified V3 envelope.
4. Bind receipt target/modality/contest/21:00 Mexico City close to the exact parsed physical manifest. Require one receipt claim per artifact type, require the receipt's `PHYSICAL-EVIDENCE-MANIFEST` claim to hash the exact original manifest bytes, and compare every artifact digest, length and contest ID.
5. Invoke the existing nested-signature RFC 3161 bundle verifier with the same exact policy envelope, manifest, artifact bytes and signature bytes. That verifier rechecks V3 key/role/artifact authorization, the detached Ed25519 signatures, the RFC 3161 token, nonce, TSA certificate chain and full accuracy interval.
6. Only after all preceding checks succeed, call `verify_independent_provenance` with the identical immutable receipt-bytes object. Require the exact `ProvenanceStatus.BLOCKED_PROVENANCE` enum.

The caller's timezone is normalized once to UTC at the composition boundary. Downstream verifiers receive that immutable UTC instant.

## Critical non-claim: receipt timestamp

The existing nested-signature RFC 3161 sidecar commits to the exact policy envelope, normalized manifest claims, original physical artifact bytes and nested signature bytes. It does **not** include the trust-receipt bytes.

Therefore this composition does not claim that the receipt itself existed before the Classic close. The receipt's `signed_at_utc` is a signed claim, not independent time evidence. The result explicitly reports:

`NOT_PROVEN_RECEIPT_BYTES_NOT_IN_TIMESTAMPED_BUNDLE`

A future receipt-time sidecar must timestamp the exact original receipt bytes (or a domain-separated bundle that includes them) and must be committed into the V2 ledger leaf and provider CAS envelope without creating a circular manifest/ledger dependency.

## Remaining blockers

- Root anchor, minimum policy sequence, TSA root, policy OID, nonce and verification clock remain caller-supplied.
- No authenticated out-of-band provisioning, anti-rollback service, trusted clock or certificate revocation/OCSP freshness is established.
- The receipt bytes are not covered by the nested-signature RFC 3161 token.
- Timestamp sidecar and token are not committed through the V2 ledger/provider CAS in this composition.
- Ledger inclusion, consistency, witness quorum, custody signatures/identity, physical source acquisition and physical truth remain unproven.
- All tests use synthetic fixtures; no test fixture is official Chispazo evidence.
- Every successful inspection remains `BLOCKED_PROVENANCE`; production remains `BLOCKED / RESEARCH_ONLY_NO_EDGE`.

## Adversarial tests

Synthetic-only tests cover: receipt signature failure before TSA/gate calls; receipt/manifest contest substitution; explicit rejection of a 15:00 De las Tres close; duplicate receipt artifact types; TSA failure before public gate; string-lookalike public-gate status; exact receipt/policy/manifest forwarding; and single normalization of a stateful caller timezone.
