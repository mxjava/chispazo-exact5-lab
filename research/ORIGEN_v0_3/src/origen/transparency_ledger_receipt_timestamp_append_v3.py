"""Append-only ledger V3 binding the receipt-inclusive RFC 3161 timestamp.

The original physical manifest remains unchanged and continues to anchor the
parent V2 nested-signature ledger entry. A distinct V3 leaf is appended after
that parent checkpoint; it commits the exact manifest, receipt, receipt-
inclusive sidecar, and second RFC 3161 token. A signed checkpoint and RFC 6962
consistency proof bind the append. This avoids a self-reference cycle in which
the manifest proof digest would otherwise depend on a checkpoint containing a
leaf that commits to a sidecar containing the full manifest digest.

This is a diagnostic composition only. Trust roots, floors, clock, provider
CAS, independent witnesses, institutional custody, and physical truth remain
unprovisioned or unverified. Every successful result remains BLOCKED_PROVENANCE.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime

from .classic_receipt_nested_timestamp_v2 import (
    ClassicReceiptNestedTimestampInspectionV2,
    canonical_classic_receipt_nested_timestamp_payload_v2,
    verify_classic_receipt_nested_timestamp_v2,
)
from .independent_trust_adapter import ProvenanceStatus
from .nested_signature_bundle_timestamp_v1 import (
    MAX_BUNDLE_BYTES,
    canonical_nested_signature_bundle_timestamp_payload_v1,
)
from .physical_evidence_manifest_v1 import (
    MAX_PHYSICAL_MANIFEST_BYTES,
    parse_unverified_physical_manifest,
)
from .physical_evidence_verifier_v2 import _utc_instant
from .rfc3161_tsa_verifier_v1 import MAX_TOKEN_BYTES
from .transparency_checkpoint_consistency_v1 import (
    MAX_CONSISTENCY_PROOF_BYTES,
    CheckpointConsistencyInspection,
    verify_checkpoint_consistency,
)
from .transparency_ledger_bundle_verifier_v2 import (
    MAX_TIMESTAMP_BUNDLE_BYTES,
    TransparencyLedgerBundleInspectionV2,
    _snapshot_exact_byte_map,
    verify_transparency_ledger_bundle_inclusion_v2,
)
from .transparency_ledger_verifier_v1 import (
    MAX_ENTRY_BYTES,
    MAX_PROOF_BYTES,
    MAX_TREE_SIZE,
    _digest,
    _exact_fields,
    _identifier,
    _load_canonical_object,
    _parse_inclusion_proof,
    _verify_inclusion,
)
from .trust_policy_envelope_v1 import MAX_POLICY_BYTES
from .trust_receipt_v1 import MAX_TRUST_RECEIPT_BYTES
from .classic_receipt_nested_timestamp_v2 import (
    MAX_RECEIPT_TIMESTAMP_BUNDLE_BYTES,
)

ENTRY_SCHEMA_V3 = "origen.transparency-ledger-receipt-timestamp-entry.v3"

RECEIPT_TIMESTAMP_APPEND_REMAINING_BLOCKERS = (
    "RECEIPT_TIMESTAMP_APPEND_LEAF_HAS_NO_INDEPENDENT_PROVIDER_CAS",
    "LOG_ROOT_AND_MONOTONIC_FLOOR_REMAIN_CALLER_SUPPLIED",
    "VERIFICATION_CLOCK_AND_TSA_REVOCATION_FRESHNESS_REMAIN_UNAUTHENTICATED",
    "INDEPENDENT_LOG_WITNESS_QUORUM_AND_GOSSIP_NOT_VERIFIED",
    "INSTITUTIONAL_SIGNER_IDENTITY_AND_DELEGATION_NOT_AUTHENTICATED",
    "PHYSICAL_ARTIFACT_ORIGIN_AND_INDEPENDENT_CUSTODY_NOT_AUTHENTICATED",
    "PROSPECTIVE_EDGE_CRITERIA_NOT_MET",
)


@dataclass(frozen=True, slots=True)
class TransparencyLedgerReceiptTimestampAppendInspectionV3:
    parent_inclusion: TransparencyLedgerBundleInspectionV2
    receipt_timestamp_inspection: ClassicReceiptNestedTimestampInspectionV2
    checkpoint_consistency: CheckpointConsistencyInspection
    ledger_id: str
    parent_entry_id: str
    receipt_entry_id: str
    parent_entry_sha256: str
    receipt_entry_sha256: str
    parent_checkpoint_sha256: str
    checkpoint_sha256: str
    manifest_sha256: str
    receipt_sha256: str
    receipt_timestamp_bundle_sha256: str
    receipt_timestamp_token_sha256: str
    receipt_inclusion_proof_sha256: str
    parent_tree_size: int
    new_tree_size: int
    receipt_leaf_index: int
    checkpoint_issued_at_utc: datetime
    receipt_timestamp_bundle_bytes_verified: bool
    receipt_timestamp_bundle_digest_committed: bool
    receipt_timestamp_token_digest_committed: bool
    receipt_timestamp_entry_inclusion_verified: bool
    receipt_existence_preclose_verified: bool
    append_only_continuity_status: str
    provenance_status: ProvenanceStatus
    remaining_blockers: tuple[str, ...]


def verify_transparency_ledger_receipt_timestamp_append_v3(
    original_receipt_bytes: bytes,
    raw_manifest_bytes: bytes,
    raw_parent_ledger_entry_bytes: bytes,
    raw_parent_inclusion_proof_bytes: bytes,
    raw_parent_checkpoint_bytes: bytes,
    raw_timestamp_bundle_bytes: bytes,
    nested_timestamp_token_der: bytes,
    raw_receipt_timestamp_bundle_bytes: bytes,
    receipt_timestamp_token_der: bytes,
    raw_receipt_ledger_entry_bytes: bytes,
    raw_receipt_inclusion_proof_bytes: bytes,
    raw_new_checkpoint_bytes: bytes,
    raw_consistency_proof_bytes: bytes,
    signed_policy_envelope_bytes: bytes,
    artifact_bytes_by_sha256: dict[str, bytes],
    signature_bytes_by_sha256: dict[str, bytes],
    *,
    pinned_log_public_key_bytes: bytes,
    expected_log_id: str,
    expected_log_key_id: str,
    minimum_parent_tree_size: int,
    minimum_new_tree_size: int,
    pinned_root_public_key_bytes: bytes,
    expected_root_key_id: str,
    minimum_policy_sequence: int,
    pinned_tsa_root_certificate_der: bytes,
    expected_tsa_root_sha256: str,
    expected_tsa_policy_oid: str,
    expected_nested_nonce: int,
    expected_receipt_nonce: int,
    verification_time: datetime,
) -> TransparencyLedgerReceiptTimestampAppendInspectionV3:
    """Verify the V2 parent, receipt timestamps, V3 append leaf, and continuity.

    The V3 receipt leaf is deliberately a separate appended log entry. It
    references the exact original manifest and parent V2 entry/checkpoint but
    does not rewrite the manifest's proof digest. Its inclusion proof is
    checked against the newly signed checkpoint; RFC 6962 consistency proves
    that the parent tree is a prefix of that checkpoint.
    """
    byte_inputs = (
        (original_receipt_bytes, "original_receipt_bytes", MAX_TRUST_RECEIPT_BYTES),
        (raw_manifest_bytes, "raw_manifest_bytes", MAX_PHYSICAL_MANIFEST_BYTES),
        (raw_parent_ledger_entry_bytes, "raw_parent_ledger_entry_bytes", MAX_ENTRY_BYTES),
        (raw_parent_inclusion_proof_bytes, "raw_parent_inclusion_proof_bytes", MAX_PROOF_BYTES),
        (raw_parent_checkpoint_bytes, "raw_parent_checkpoint_bytes", 16_384),
        (raw_timestamp_bundle_bytes, "raw_timestamp_bundle_bytes", MAX_TIMESTAMP_BUNDLE_BYTES),
        (nested_timestamp_token_der, "nested_timestamp_token_der", MAX_TOKEN_BYTES),
        (
            raw_receipt_timestamp_bundle_bytes,
            "raw_receipt_timestamp_bundle_bytes",
            MAX_RECEIPT_TIMESTAMP_BUNDLE_BYTES,
        ),
        (receipt_timestamp_token_der, "receipt_timestamp_token_der", MAX_TOKEN_BYTES),
        (raw_receipt_ledger_entry_bytes, "raw_receipt_ledger_entry_bytes", MAX_ENTRY_BYTES),
        (
            raw_receipt_inclusion_proof_bytes,
            "raw_receipt_inclusion_proof_bytes",
            MAX_PROOF_BYTES,
        ),
        (raw_new_checkpoint_bytes, "raw_new_checkpoint_bytes", 16_384),
        (raw_consistency_proof_bytes, "raw_consistency_proof_bytes", MAX_CONSISTENCY_PROOF_BYTES),
        (signed_policy_envelope_bytes, "signed_policy_envelope_bytes", MAX_POLICY_BYTES),
    )
    for value, field, maximum in byte_inputs:
        if type(value) is not bytes or not 1 <= len(value) <= maximum:
            raise ValueError(f"{field} must be exact non-empty bytes within its size limit")
    if type(pinned_log_public_key_bytes) is not bytes or len(pinned_log_public_key_bytes) != 32:
        raise ValueError("pinned_log_public_key_bytes must be exactly 32 bytes")
    if type(pinned_root_public_key_bytes) is not bytes or len(pinned_root_public_key_bytes) != 32:
        raise ValueError("pinned_root_public_key_bytes must be exactly 32 bytes")
    if type(pinned_tsa_root_certificate_der) is not bytes or not pinned_tsa_root_certificate_der:
        raise ValueError("pinned_tsa_root_certificate_der must be non-empty exact bytes")
    if type(minimum_parent_tree_size) is not int or not 1 <= minimum_parent_tree_size <= MAX_TREE_SIZE:
        raise ValueError("minimum_parent_tree_size must be a positive signed 64-bit integer")
    if type(minimum_new_tree_size) is not int or not 1 <= minimum_new_tree_size <= MAX_TREE_SIZE:
        raise ValueError("minimum_new_tree_size must be a positive signed 64-bit integer")

    # Normalize the caller's potentially stateful timezone exactly once. Every
    # nested verifier receives this immutable UTC instant.
    verified_at = _utc_instant(verification_time, "verification_time")
    expected_log_id = _identifier(expected_log_id, "expected_log_id")
    expected_log_key_id = _identifier(expected_log_key_id, "expected_log_key_id")

    artifacts = _snapshot_exact_byte_map(
        artifact_bytes_by_sha256, "artifact_bytes_by_sha256"
    )
    signatures = _snapshot_exact_byte_map(
        signature_bytes_by_sha256, "signature_bytes_by_sha256"
    )

    # Rebuild both exact sidecars before cryptographic work. The receipt V2
    # sidecar contains the full original manifest digest, so it cannot be
    # placed in the manifest-anchored parent leaf without a hash dependency
    # cycle. It is instead committed in the distinct V3 append leaf below.
    nested_bundle = canonical_nested_signature_bundle_timestamp_payload_v1(
        raw_manifest_bytes,
        signed_policy_envelope_bytes,
        artifacts,
        signatures,
    )
    if nested_bundle != raw_timestamp_bundle_bytes:
        raise ValueError("parent timestamp bundle does not equal the canonical exact-evidence sidecar")
    manifest_sha256 = hashlib.sha256(raw_manifest_bytes).hexdigest()
    policy_sha256 = hashlib.sha256(signed_policy_envelope_bytes).hexdigest()
    receipt_sha256 = hashlib.sha256(original_receipt_bytes).hexdigest()
    receipt_bundle = canonical_classic_receipt_nested_timestamp_payload_v2(
        original_receipt_bytes,
        nested_bundle,
        nested_timestamp_token_der,
        manifest_sha256=manifest_sha256,
        policy_envelope_sha256=policy_sha256,
    )
    if receipt_bundle != raw_receipt_timestamp_bundle_bytes:
        raise ValueError(
            "receipt timestamp bundle bytes do not equal the canonical receipt-inclusive sidecar"
        )
    receipt_bundle_sha256 = hashlib.sha256(receipt_bundle).hexdigest()
    receipt_token_sha256 = hashlib.sha256(receipt_timestamp_token_der).hexdigest()

    manifest = parse_unverified_physical_manifest(raw_manifest_bytes)
    ledger_id = _identifier(manifest.ledger_anchor.ledger_id, "manifest ledger_id")
    parent_entry_id = _identifier(manifest.ledger_anchor.entry_id, "manifest parent entry_id")

    # The V3 append record is not the manifest-anchored parent entry. It has
    # its own unique identifier and a separate proof against the new checkpoint.
    receipt_entry = _load_canonical_object(
        raw_receipt_ledger_entry_bytes,
        maximum=MAX_ENTRY_BYTES,
        label="V3 receipt timestamp ledger entry",
    )
    _exact_fields(
        receipt_entry,
        {
            "schema_version",
            "ledger_id",
            "entry_id",
            "parent_entry_id",
            "parent_entry_sha256",
            "parent_checkpoint_sha256",
            "parent_tree_size",
            "manifest_sha256",
            "receipt_sha256",
            "receipt_timestamp_bundle_sha256",
            "receipt_timestamp_token_sha256",
        },
        "V3 receipt timestamp ledger entry",
    )
    if receipt_entry["schema_version"] != ENTRY_SCHEMA_V3:
        raise ValueError("unsupported receipt timestamp ledger entry schema")
    if _identifier(receipt_entry["ledger_id"], "V3 ledger entry ledger_id") != ledger_id:
        raise ValueError("V3 ledger entry ledger_id does not match the parent manifest")
    receipt_entry_id = _identifier(receipt_entry["entry_id"], "V3 ledger entry entry_id")
    if receipt_entry_id == parent_entry_id:
        raise ValueError("V3 receipt timestamp entry_id must differ from the parent V2 entry_id")
    if _identifier(receipt_entry["parent_entry_id"], "V3 parent_entry_id") != parent_entry_id:
        raise ValueError("V3 receipt timestamp leaf does not name the exact parent V2 entry")
    if _digest(receipt_entry["parent_entry_sha256"], "parent_entry_sha256") != hashlib.sha256(
        raw_parent_ledger_entry_bytes
    ).hexdigest():
        raise ValueError("V3 receipt timestamp leaf parent V2 entry digest does not match exact bytes")
    if _digest(receipt_entry["parent_checkpoint_sha256"], "parent_checkpoint_sha256") != hashlib.sha256(
        raw_parent_checkpoint_bytes
    ).hexdigest():
        raise ValueError("V3 receipt timestamp leaf parent checkpoint digest does not match exact bytes")
    parent_tree_size_claim = receipt_entry["parent_tree_size"]
    if type(parent_tree_size_claim) is not int or not 1 <= parent_tree_size_claim <= MAX_TREE_SIZE:
        raise ValueError("V3 parent_tree_size must be a positive signed 64-bit integer")
    if _digest(receipt_entry["manifest_sha256"], "manifest_sha256") != manifest_sha256:
        raise ValueError("V3 receipt timestamp leaf does not bind the exact original manifest bytes")
    if _digest(receipt_entry["receipt_sha256"], "receipt_sha256") != receipt_sha256:
        raise ValueError("V3 receipt timestamp leaf does not bind the exact original receipt bytes")
    if _digest(
        receipt_entry["receipt_timestamp_bundle_sha256"],
        "receipt_timestamp_bundle_sha256",
    ) != receipt_bundle_sha256:
        raise ValueError("V3 receipt timestamp leaf does not commit to the exact receipt-inclusive bundle")
    if _digest(
        receipt_entry["receipt_timestamp_token_sha256"],
        "receipt_timestamp_token_sha256",
    ) != receipt_token_sha256:
        raise ValueError("V3 receipt timestamp leaf does not commit to the exact receipt timestamp token")

    # First verify the already-anchored parent V2 entry. It commits the exact
    # nested-signature sidecar and first token under the original manifest.
    parent_inclusion = verify_transparency_ledger_bundle_inclusion_v2(
        raw_manifest_bytes,
        raw_parent_ledger_entry_bytes,
        raw_parent_inclusion_proof_bytes,
        raw_parent_checkpoint_bytes,
        raw_timestamp_bundle_bytes,
        nested_timestamp_token_der,
        signed_policy_envelope_bytes,
        artifacts,
        signatures,
        pinned_log_public_key_bytes=pinned_log_public_key_bytes,
        expected_log_id=expected_log_id,
        expected_log_key_id=expected_log_key_id,
        minimum_tree_size=minimum_parent_tree_size,
        pinned_root_public_key_bytes=pinned_root_public_key_bytes,
        expected_root_key_id=expected_root_key_id,
        minimum_policy_sequence=minimum_policy_sequence,
        pinned_tsa_root_certificate_der=pinned_tsa_root_certificate_der,
        expected_tsa_root_sha256=expected_tsa_root_sha256,
        expected_tsa_policy_oid=expected_tsa_policy_oid,
        expected_nonce=expected_nested_nonce,
        verification_time=verified_at,
    )
    if type(parent_inclusion) is not TransparencyLedgerBundleInspectionV2:
        raise TypeError("parent V2 ledger verifier returned an unexpected result type")
    if parent_inclusion.ledger_id != ledger_id or parent_inclusion.entry_id != parent_entry_id:
        raise RuntimeError("parent V2 ledger verifier did not bind the exact manifest anchor")
    if parent_inclusion.ledger_entry_sha256 != hashlib.sha256(
        raw_parent_ledger_entry_bytes
    ).hexdigest():
        raise RuntimeError("parent V2 ledger verifier did not bind the exact parent entry bytes")
    if parent_inclusion.checkpoint_sha256 != hashlib.sha256(
        raw_parent_checkpoint_bytes
    ).hexdigest():
        raise RuntimeError("parent V2 ledger verifier did not bind the exact parent checkpoint bytes")
    if parent_inclusion.tree_size != parent_tree_size_claim:
        raise ValueError("V3 parent_tree_size does not match the verified parent checkpoint")
    if parent_inclusion.timestamp_bundle_sha256 != hashlib.sha256(nested_bundle).hexdigest():
        raise RuntimeError("parent V2 ledger verifier did not bind the exact nested timestamp bundle")
    if parent_inclusion.timestamp_token_sha256 != hashlib.sha256(
        nested_timestamp_token_der
    ).hexdigest():
        raise RuntimeError("parent V2 ledger verifier did not bind the exact first timestamp token")

    # Parse the separate V3 proof now and reject any leaf index that is not
    # strictly beyond the verified parent tree before doing the second TSA
    # verification. The signed checkpoint and Merkle path are authenticated
    # below after the consistency proof is verified.
    receipt_leaf_index, receipt_audit_path = _parse_inclusion_proof(
        raw_receipt_inclusion_proof_bytes,
        # This proof is a separate witness for the appended leaf; unlike the
        # parent proof, it is intentionally not written back into the original
        # manifest because doing so would recreate the full-manifest hash cycle.
        expected_proof_sha256=hashlib.sha256(raw_receipt_inclusion_proof_bytes).hexdigest(),
        expected_ledger_id=ledger_id,
        expected_entry_id=receipt_entry_id,
        expected_log_id=expected_log_id,
        expected_checkpoint_sha256=hashlib.sha256(raw_new_checkpoint_bytes).hexdigest(),
    )
    if receipt_leaf_index < parent_inclusion.tree_size:
        raise ValueError("receipt timestamp V3 leaf must be appended after the parent tree")

    # Verify the root-signed receipt and both RFC 3161 tokens using the exact
    # same receipt, manifest, policy, artifact, signature, and token bytes.
    receipt_timestamp_inspection = verify_classic_receipt_nested_timestamp_v2(
        original_receipt_bytes,
        raw_manifest_bytes,
        signed_policy_envelope_bytes,
        artifacts,
        signatures,
        nested_timestamp_token_der,
        receipt_timestamp_token_der,
        pinned_root_public_key_bytes=pinned_root_public_key_bytes,
        expected_root_key_id=expected_root_key_id,
        minimum_policy_sequence=minimum_policy_sequence,
        pinned_tsa_root_certificate_der=pinned_tsa_root_certificate_der,
        expected_tsa_root_sha256=expected_tsa_root_sha256,
        expected_tsa_policy_oid=expected_tsa_policy_oid,
        expected_nested_nonce=expected_nested_nonce,
        expected_receipt_nonce=expected_receipt_nonce,
        verification_time=verified_at,
    )
    if type(receipt_timestamp_inspection) is not ClassicReceiptNestedTimestampInspectionV2:
        raise TypeError("receipt-inclusive timestamp verifier returned an unexpected result type")
    if receipt_timestamp_inspection.provenance_status is not ProvenanceStatus.BLOCKED_PROVENANCE:
        raise RuntimeError("receipt-inclusive timestamp verifier returned an unexpected provenance status")
    if receipt_timestamp_inspection.receipt_sha256 != receipt_sha256:
        raise RuntimeError("receipt-inclusive timestamp verifier did not bind the exact receipt bytes")
    if receipt_timestamp_inspection.manifest_sha256 != manifest_sha256:
        raise RuntimeError("receipt-inclusive timestamp verifier did not bind the exact manifest bytes")
    if receipt_timestamp_inspection.policy_envelope_sha256 != policy_sha256:
        raise RuntimeError("receipt-inclusive timestamp verifier did not bind the exact policy bytes")
    if receipt_timestamp_inspection.nested_bundle_sha256 != parent_inclusion.timestamp_bundle_sha256:
        raise RuntimeError("receipt-inclusive timestamp verifier and parent ledger disagree on nested bundle bytes")
    if receipt_timestamp_inspection.nested_timestamp_token_sha256 != parent_inclusion.timestamp_token_sha256:
        raise RuntimeError("receipt-inclusive timestamp verifier and parent ledger disagree on first token bytes")
    if receipt_timestamp_inspection.receipt_timestamp_bundle_sha256 != receipt_bundle_sha256:
        raise RuntimeError("receipt-inclusive timestamp verifier did not bind the exact V2 sidecar bytes")
    if receipt_timestamp_inspection.receipt_timestamp_token_sha256 != receipt_token_sha256:
        raise RuntimeError("receipt-inclusive timestamp verifier did not bind the exact second token bytes")
    if receipt_timestamp_inspection.receipt_existence_preclose_verified is not True:
        raise RuntimeError("receipt-inclusive timestamp verifier did not establish bounded pre-close existence")

    close_text = manifest.target.draw_close_at_utc
    if type(close_text) is not str or not close_text.endswith("Z"):
        raise ValueError("manifest Classic close must be canonical UTC")
    close_at = _utc_instant(
        datetime.fromisoformat(close_text[:-1] + "+00:00"),
        "manifest Classic close",
    )
    nested_upper = _utc_instant(
        receipt_timestamp_inspection.nested_timestamp.accuracy_upper_bound_utc,
        "nested RFC 3161 accuracy upper bound",
    )
    receipt_lower = _utc_instant(
        receipt_timestamp_inspection.receipt_timestamp_accuracy_lower_bound_utc,
        "receipt RFC 3161 accuracy lower bound",
    )
    receipt_upper = _utc_instant(
        receipt_timestamp_inspection.receipt_timestamp_accuracy_upper_bound_utc,
        "receipt RFC 3161 accuracy upper bound",
    )
    if receipt_lower <= nested_upper:
        raise ValueError("receipt timestamp interval must be strictly later than the nested timestamp interval")
    if receipt_upper >= close_at:
        raise ValueError("receipt timestamp accuracy upper bound must be strictly before Classic close")

    # The new checkpoint is signed and consistent with the exact parent
    # checkpoint. Its issuance time must postdate token 2's complete accuracy
    # interval, and the receipt leaf must be a newly appended leaf.
    consistency = verify_checkpoint_consistency(
        raw_parent_checkpoint_bytes,
        raw_new_checkpoint_bytes,
        raw_consistency_proof_bytes,
        pinned_log_public_key_bytes=pinned_log_public_key_bytes,
        expected_log_id=expected_log_id,
        expected_key_id=expected_log_key_id,
        minimum_new_tree_size=minimum_new_tree_size,
        verification_time=verified_at,
    )
    if type(consistency) is not CheckpointConsistencyInspection:
        raise TypeError("checkpoint consistency verifier returned an unexpected result type")
    if consistency.old_checkpoint_sha256 != parent_inclusion.checkpoint_sha256:
        raise ValueError("consistency proof old checkpoint does not match the verified parent checkpoint")
    if consistency.old_tree_size != parent_inclusion.tree_size:
        raise ValueError("consistency proof old tree size does not match the verified parent tree")
    if consistency.new_checkpoint_sha256 != hashlib.sha256(raw_new_checkpoint_bytes).hexdigest():
        raise RuntimeError("consistency verifier did not bind the exact new checkpoint bytes")
    if consistency.new_tree_size <= consistency.old_tree_size:
        raise ValueError("receipt timestamp V3 append requires a strictly larger tree")
    if consistency.new_issued_at_utc <= receipt_upper:
        raise ValueError(
            "new ledger checkpoint must be strictly later than the receipt timestamp accuracy upper bound"
        )

    if receipt_leaf_index >= consistency.new_tree_size:
        raise ValueError("receipt timestamp V3 leaf index must be smaller than new checkpoint tree_size")
    _verify_inclusion(
        raw_receipt_ledger_entry_bytes,
        receipt_leaf_index,
        consistency.new_tree_size,
        receipt_audit_path,
        bytes.fromhex(consistency.new_root_sha256),
    )

    blockers = tuple(dict.fromkeys((
        *parent_inclusion.remaining_blockers,
        *receipt_timestamp_inspection.remaining_blockers,
        *consistency.remaining_blockers,
        *RECEIPT_TIMESTAMP_APPEND_REMAINING_BLOCKERS,
    )))
    return TransparencyLedgerReceiptTimestampAppendInspectionV3(
        parent_inclusion=parent_inclusion,
        receipt_timestamp_inspection=receipt_timestamp_inspection,
        checkpoint_consistency=consistency,
        ledger_id=ledger_id,
        parent_entry_id=parent_entry_id,
        receipt_entry_id=receipt_entry_id,
        parent_entry_sha256=hashlib.sha256(raw_parent_ledger_entry_bytes).hexdigest(),
        receipt_entry_sha256=hashlib.sha256(raw_receipt_ledger_entry_bytes).hexdigest(),
        parent_checkpoint_sha256=parent_inclusion.checkpoint_sha256,
        checkpoint_sha256=consistency.new_checkpoint_sha256,
        manifest_sha256=manifest_sha256,
        receipt_sha256=receipt_sha256,
        receipt_timestamp_bundle_sha256=receipt_bundle_sha256,
        receipt_timestamp_token_sha256=receipt_token_sha256,
        receipt_inclusion_proof_sha256=hashlib.sha256(
            raw_receipt_inclusion_proof_bytes
        ).hexdigest(),
        parent_tree_size=parent_inclusion.tree_size,
        new_tree_size=consistency.new_tree_size,
        receipt_leaf_index=receipt_leaf_index,
        checkpoint_issued_at_utc=consistency.new_issued_at_utc,
        receipt_timestamp_bundle_bytes_verified=True,
        receipt_timestamp_bundle_digest_committed=True,
        receipt_timestamp_token_digest_committed=True,
        receipt_timestamp_entry_inclusion_verified=True,
        receipt_existence_preclose_verified=True,
        append_only_continuity_status="CONSISTENCY_VERIFIED_RECEIPT_TIMESTAMP_LEAF_APPENDED",
        provenance_status=ProvenanceStatus.BLOCKED_PROVENANCE,
        remaining_blockers=blockers,
    )
