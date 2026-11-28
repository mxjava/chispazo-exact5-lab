# ORIGEN v0.3 — signed-policy to nested-signature composition v2

Date: 2026-11-28

## Purpose

This research-only composition ports the nested physical-manifest signature verifier onto the current PR #41/#167 trust-policy and receipt-attestation contract. It does not merge older policy schemas or enable production.

The previous nested-signature branch used a different VerifiedTrustPolicy shape with a caller-independent required_artifact_types field and called an older verify_independent_provenance signature. That contract is incompatible with the newer policy envelope, whose verified result contains the root fingerprint, key ID, sequence, validity window and issuer keys, while the public provenance gate accepts only exact receipt bytes and remains fail-closed.

## Deployment-facing API

verify_independent_provenance_with_signed_policy_and_nested_signatures

Inputs:
- exact original root-signed receipt bytes;
- exact original physical-manifest bytes;
- exact signed policy-envelope bytes;
- root public-key pin, expected root key ID and minimum sequence;
- one caller-supplied verification instant;
- exact artifact bytes keyed by SHA-256;
- exact detached signature bytes keyed by SHA-256.

The function rejects non-bytes, empty and oversized receipt inputs before parsing/verifying the signed policy. It samples the caller timezone once and freezes the result as UTC. It creates the VerifiedTrustPolicy internally from the exact canonical signed envelope; it does not accept a caller-supplied verified-policy object.

## Verification order

1. Bound and validate the original receipt input.
2. Verify the exact signed policy envelope against the supplied root pin, key ID and minimum sequence.
3. Revalidate the policy's root fingerprint, key ID, sequence floor and validity while verifying the root Ed25519 receipt attestation.
4. Parse the physical manifest and enforce the schema's exact 17 required physical artifact types plus the PHYSICAL-EVIDENCE-MANIFEST receipt claim.
5. Bind receipt target modality, contest ID and 21:00 Classic close to the manifest target.
6. Bind the exact manifest bytes and every original artifact byte string to the receipt and manifest SHA-256/length claims.
7. Require the exact detached-signature digest set; verify every original signature byte string and Ed25519 signature over the canonical domain-separated manifest claims.
8. Only after all preceding checks succeed, re-enter the public verify_independent_provenance gate with the identical receipt-bytes object. The only acceptable result remains exactly BLOCKED_PROVENANCE.

The 17 required artifact types are enforced by the physical-manifest schema, not represented as a signed policy field in the current PR #41 envelope. This is an explicit schema contract; it must not be described as a policy-signed allowlist.

## Explicit security limits

- Root pin, root key ID, minimum sequence and verification clock remain caller/deployment supplied. This does not authenticate their provisioning or provide trusted time.
- VerifiedTrustPolicy is an application-level misuse guard, not an unforgeable capability against arbitrary Python execution.
- Nested signer roles remain claims; policy v1 does not authorize institutional roles.
- Detached Ed25519 signatures have no independently proven creation time. Key validity is checked at verification time only.
- RFC 3161 tokens, TSA certificate revocation, ledger inclusion/checkpoint continuity/witness quorum, custody receipt signatures, custodian identity and independent retention are not verified by this composition.
- Matching hashes and valid signatures do not establish physical truth or that the source records describe the actual draw.
- All tests use ephemeral synthetic keys, receipts, manifest bytes, artifacts and signatures. No synthetic fixture is institutional evidence.

Every successful local inspection still returns BLOCKED_PROVENANCE; production remains BLOCKED / RESEARCH_ONLY_NO_EDGE.

## Input preflight refinement

The current implementation also rejects an oversized physical manifest and over-count artifact/signature maps before verifying the signed policy envelope. The artifact and signature maps are snapshotted with explicit entry ceilings before root receipt verification. The manifest bytes supplied in the artifact map must equal the exact original manifest bytes passed to the verifier.
