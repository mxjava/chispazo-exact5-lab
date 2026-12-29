# ORIGEN — receipt-inclusive Classic timestamp bundle V2

Date: 2026-11-28

**Classification: RESEARCH ONLY / FAIL CLOSED.** This increment closes one precise gap in the V1 composition: the trust-receipt bytes themselves were not included in the RFC 3161 message imprint. It does not authenticate a real Lotería Nacional record or enable production.

## Two-token composition

The V2 verifier requires two distinct RFC 3161 nonces and tokens:

1. Token 1 verifies the existing V1 nested-signature sidecar. That sidecar binds the canonicalized physical-manifest claims (omitting only the manifest's ledger inclusion-proof digest), exact signed V3 policy-envelope bytes, all exact physical artifact bytes, and every exact detached Ed25519 signature.
2. The V2 receipt-inclusive sidecar is canonical JSON containing:
   - the exact original trust-receipt bytes and their SHA-256;
   - the exact canonical V1 nested-bundle bytes and their SHA-256;
   - the exact first RFC 3161 token DER and its SHA-256;
   - the raw manifest and policy-envelope SHA-256 values.
3. Token 2 verifies the V2 sidecar. Its complete accuracy interval must be strictly later than token 1's accuracy upper bound, and its upper bound must be strictly before the exact Classic 21:00 Mexico City close.
4. Both timestamp intervals must fall within the signed V3 policy's effective/expiry interval.
5. Only after receipt signature, manifest binding, nested signatures, both TSA tokens and all time-bound checks succeed does the verifier call the public independent-provenance gate with the identical receipt-bytes object. The gate must return exactly BLOCKED_PROVENANCE.

Token 2 is deliberately not included in the V2 payload it timestamps. The two nonces must be distinct. The V2 payload carries the exact first token DER and exact nested bundle bytes, not caller-supplied digest-only substitutes.

## Why the ordering matters

The second token's lower accuracy bound must be later than the first token's upper accuracy bound. This prevents an ambiguous or overlapping ordering between the nested-evidence timestamp and the receipt-inclusive timestamp. The second token therefore proves that the exact signed receipt and the already-timestamped nested-evidence package co-existed by a bounded time before Classic close. Its imprint algorithm is required to be SHA-256. The receipt's signed_at_utc claim must not postdate the second token's accuracy upper bound; this rejects a contradiction but does not authenticate the claimed signing instant.

The existing manifest/ledger cycle is not changed: the V1 nested bundle continues to omit only ledger_anchor.inclusion_proof_sha256. The receipt-inclusive V2 sidecar is still not committed to a ledger leaf in this increment. A follow-up ledger V3 contract must commit to the V2 sidecar digest and token-2 digest while preserving the same acyclic dependency.

## Adversarial coverage

Synthetic-only tests cover:
- exact receipt, V1 bundle and first-token bytes in the V2 payload;
- payload change when receipt bytes change;
- receipt-signature failure before either timestamp step or the public gate;
- rejection of nonce reuse;
- rejection of token-2 accuracy intervals that overlap or precede token 1;
- rejection at or after the Classic close;
- explicit rejection of the De las Tres 15:00 close;
- exact final BLOCKED_PROVENANCE enum behavior;
- single sampling of a stateful caller timezone.

## Explicit limits

- Root and TSA pins, policy sequence floor and verification clock remain caller inputs.
- No institutional root provisioning, durable anti-rollback state, trusted clock or TSA revocation/OCSP freshness is established.
- The V2 receipt-inclusive sidecar is not yet committed into a V3 transparency-ledger leaf or provider CAS envelope.
- Ledger inclusion/consistency, independent witnesses, custody identity/retention, physical source authenticity and physical truth remain unproven.
- All fixtures are synthetic. They are not official Chispazo evidence.
- The public provenance gate remains BLOCKED_PROVENANCE; production remains BLOCKED / RESEARCH_ONLY_NO_EDGE.

V294 remains frozen. The canonical historical CSV is untouched. No main write, merge, canonical append, model retuning or promotion is part of this increment.
