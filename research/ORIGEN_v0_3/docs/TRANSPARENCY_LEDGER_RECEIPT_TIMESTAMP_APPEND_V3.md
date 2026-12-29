# ORIGEN — append-only receipt-inclusive timestamp ledger V3

Date: 2026-11-28

**Classification: RESEARCH ONLY / FAIL CLOSED.** This increment composes the receipt-inclusive two-token RFC 3161 proof from PR #171 with the already included V2 nested-signature ledger entry. It adds a separate append-only V3 leaf and verifies a signed checkpoint plus RFC 6962 consistency from the parent V2 checkpoint.

## Why the V3 leaf is a separate append

PR #171's receipt-inclusive V2 sidecar contains the SHA-256 of the complete original manifest bytes. The original manifest contains the V2 inclusion-proof digest. That proof binds the checkpoint bytes; the checkpoint root commits to the ledger leaf.

If the V2 receipt-sidecar digest were inserted into the same manifest-anchored leaf, the dependency would be:

`manifest -> receipt sidecar -> ledger leaf -> checkpoint -> inclusion proof -> manifest`

This is a self-reference cycle, not an acyclic hash construction. Rewriting the manifest proof digest after building the leaf changes the manifest hash and therefore changes the receipt-sidecar hash again.

V3 does **not** rewrite the manifest. The manifest continues to anchor the already-existing parent V2 entry. The receipt-inclusive evidence is committed by a distinct V3 leaf appended after the parent checkpoint. This keeps the complete manifest hash stable and gives the new leaf a separate inclusion proof.

## V3 append-leaf schema

The canonical V3 leaf has exactly these fields:

- `schema_version`: `origen.transparency-ledger-receipt-timestamp-entry.v3`
- `ledger_id`: the same ledger as the parent manifest
- `entry_id`: a new identifier, distinct from the parent V2 entry
- `parent_entry_id`: exact manifest-anchored V2 entry ID
- `parent_entry_sha256`: SHA-256 of the exact parent V2 ledger-entry bytes
- `parent_checkpoint_sha256`: SHA-256 of the exact parent signed-checkpoint bytes
- `parent_tree_size`: tree size of that verified parent checkpoint
- `manifest_sha256`: SHA-256 of the exact unchanged original manifest bytes
- `receipt_sha256`: SHA-256 of the exact original signed receipt bytes
- `receipt_timestamp_bundle_sha256`: SHA-256 of the exact receipt-inclusive V2 sidecar
- `receipt_timestamp_token_sha256`: SHA-256 of the exact second RFC 3161 token DER

The parent V2 entry remains responsible for committing to the exact V1 nested-signature bundle and first RFC 3161 token. The V3 leaf references that parent entry by exact bytes and checkpoint.

## Verification order

1. Snapshot exact artifact/signature byte maps and rebuild the V1 and receipt-inclusive V2 sidecars. Reject any byte mismatch.
2. Parse the canonical V3 leaf and check its parent-entry, parent-checkpoint, manifest, receipt, sidecar and second-token digests.
3. Verify the manifest-anchored parent V2 ledger inclusion against the exact parent checkpoint.
4. Verify the root-signed receipt, nested signatures, token 1 and token 2 using the same immutable receipt/manifest/policy/artifact/signature/token bytes. Require the exact `BLOCKED_PROVENANCE` status.
5. Parse the separate V3 inclusion proof and require its leaf index to be at or beyond the verified parent tree size.
6. Verify the parent-to-new signed-checkpoint consistency proof. Require the new checkpoint issuance time to be strictly later than token 2's accuracy upper bound.
7. Verify the V3 leaf's Merkle inclusion against the new checkpoint root.

The V3 inclusion proof is intentionally not written into the original manifest. Its canonical bytes, entry ID, log ID, and checkpoint digest are checked against the signed new checkpoint and Merkle path. The append-only consistency proof establishes that the parent tree is a prefix of the new tree.

## Adversarial coverage

Synthetic tests cover exact parent binding, exact receipt/sidecar/token-2 commitments, sidecar mutation, leaf digest substitution, parent substitution, non-appended leaf indexes, checkpoint chronology, stateful timezone normalization, and preservation of the original manifest proof.

## Explicit limits

- The verifier still accepts caller-supplied log/root/TSA pins, sequence floors and verification clock.
- TSA revocation/OCSP freshness, log governance, independent witness quorum and split-view gossip are not verified.
- No deployment provider CAS commits this V3 append or its monotonic watermark yet.
- No institutional signer identity/delegation, original physical source authenticity, independent custody or physical truth is established.
- All tests use synthetic keys, receipts, artifacts, timestamp tokens and log records.
- The public provenance result remains `BLOCKED_PROVENANCE`; production remains `BLOCKED / RESEARCH_ONLY_NO_EDGE`.

V294 remains frozen. The canonical history is untouched. No main write, merge, canonical append, model retuning or promotion is part of this increment.
