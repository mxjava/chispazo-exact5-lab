"""Structural V3 receipt-append validation for the provider CAS boundary.

This module binds the exact parent V2 leaf, receipt-inclusive sidecar, second
RFC 3161 token, V3 leaf, inclusion proof, and checkpoint consistency bytes.
It is deliberately not a cryptographic verifier: a deployment provider must
repeat the cryptographic checks against provider-owned trust roots and durable
state inside its linearizable CAS transaction.
"""
from __future__ import annotations

import hashlib


def validate_external_evidence_advance_v3_bundle(copied: object) -> None:
    from .classic_receipt_nested_timestamp_v2 import (
        MAX_RECEIPT_TIMESTAMP_BUNDLE_BYTES,
        canonical_classic_receipt_nested_timestamp_payload_v2,
    )
    from .nested_signature_bundle_timestamp_v1 import (
        canonical_nested_signature_bundle_timestamp_payload_v1,
    )
    from .physical_evidence_manifest_v1 import parse_unverified_physical_manifest
    from .transparency_checkpoint_consistency_v1 import (
        CONSISTENCY_PROOF_SCHEMA,
        MAX_CONSISTENCY_PROOF_BYTES,
    )
    from .transparency_ledger_bundle_verifier_v2 import ENTRY_SCHEMA_V2
    from .transparency_ledger_receipt_timestamp_append_v3 import ENTRY_SCHEMA_V3
    from .transparency_ledger_verifier_v1 import (
        CHECKPOINT_SCHEMA,
        _digest,
        _exact_fields,
        _load_canonical_object,
        _manifest_commitment_sha256,
        _parse_inclusion_proof,
    )
    from .rfc3161_tsa_verifier_v1 import (
        MAX_TOKEN_BYTES,
        extract_rfc3161_nonce_from_token_der,
    )

    manifest = parse_unverified_physical_manifest(copied.raw_manifest_bytes)
    ledger_id = manifest.ledger_anchor.ledger_id
    parent_entry_id = manifest.ledger_anchor.entry_id
    manifest_sha256 = hashlib.sha256(copied.raw_manifest_bytes).hexdigest()
    policy_sha256 = hashlib.sha256(copied.raw_policy_envelope_bytes).hexdigest()
    receipt_sha256 = hashlib.sha256(copied.raw_receipt_bytes).hexdigest()

    nested_bundle = canonical_nested_signature_bundle_timestamp_payload_v1(
        copied.raw_manifest_bytes,
        copied.raw_policy_envelope_bytes,
        dict(copied.raw_artifact_bytes_by_sha256),
        dict(copied.raw_signature_bytes_by_sha256),
    )
    if nested_bundle != copied.raw_timestamp_bundle_bytes:
        raise ValueError("V3 parent timestamp bundle does not equal the canonical exact-evidence sidecar")
    nested_token_sha256 = hashlib.sha256(
        copied.raw_nested_signature_bundle_timestamp_token_der
    ).hexdigest()
    if extract_rfc3161_nonce_from_token_der(
        copied.raw_nested_signature_bundle_timestamp_token_der
    ) != copied.nested_signature_bundle_timestamp_nonce:
        raise ValueError("V3 parent RFC 3161 token nonce does not match its provider challenge")

    parent_entry = _load_canonical_object(
        copied.raw_ledger_entry_bytes,
        maximum=65_536,
        label="V3 parent V2 ledger entry",
    )
    _exact_fields(
        parent_entry,
        {
            "schema_version",
            "ledger_id",
            "entry_id",
            "manifest_commitment_sha256",
            "artifact_sha256s",
            "timestamp_bundle_sha256",
            "timestamp_token_sha256",
        },
        "V3 parent V2 ledger entry",
    )
    if parent_entry["schema_version"] != ENTRY_SCHEMA_V2:
        raise ValueError("V3 parent ledger entry must be the exact V2 timestamp-committing leaf")
    if parent_entry["ledger_id"] != ledger_id or parent_entry["entry_id"] != parent_entry_id:
        raise ValueError("V3 parent ledger entry does not match the exact manifest anchor")
    if _digest(parent_entry["manifest_commitment_sha256"], "parent manifest commitment") != _manifest_commitment_sha256(copied.raw_manifest_bytes):
        raise ValueError("V3 parent ledger entry does not commit to the exact normalized manifest")
    expected_artifacts = tuple(sorted(item.sha256 for item in manifest.artifacts))
    actual_artifacts = parent_entry["artifact_sha256s"]
    if type(actual_artifacts) is not list or tuple(
        _digest(item, "parent artifact digest") for item in actual_artifacts
    ) != expected_artifacts:
        raise ValueError("V3 parent ledger entry artifact digests do not match the exact manifest")
    if _digest(parent_entry["timestamp_bundle_sha256"], "parent timestamp bundle digest") != hashlib.sha256(nested_bundle).hexdigest():
        raise ValueError("V3 parent ledger entry does not commit to the exact nested timestamp bundle")
    if _digest(parent_entry["timestamp_token_sha256"], "parent timestamp token digest") != nested_token_sha256:
        raise ValueError("V3 parent ledger entry does not commit to the exact first timestamp token")

    parent_checkpoint = _load_canonical_object(
        copied.raw_old_checkpoint_bytes,
        maximum=16_384,
        label="V3 parent signed checkpoint",
    )
    checkpoint_fields = {
        "schema_version",
        "log_id",
        "key_id",
        "tree_size",
        "root_hash",
        "issued_at_utc",
        "signature_b64",
    }
    _exact_fields(parent_checkpoint, checkpoint_fields, "V3 parent signed checkpoint")
    if parent_checkpoint["schema_version"] != CHECKPOINT_SCHEMA:
        raise ValueError("V3 parent checkpoint schema is unsupported")
    if parent_checkpoint["log_id"] != copied.log_id or parent_checkpoint["key_id"] != copied.log_key_id:
        raise ValueError("V3 parent checkpoint identity does not match the provider envelope")
    if type(parent_checkpoint["tree_size"]) is not int or parent_checkpoint["tree_size"] != copied.old_tree_size:
        raise ValueError("V3 parent checkpoint tree size does not match the provider envelope")
    if _digest(parent_checkpoint["root_hash"], "parent checkpoint root") != copied.old_root_sha256:
        raise ValueError("V3 parent checkpoint root does not match the provider envelope")
    _parse_inclusion_proof(
        copied.raw_inclusion_proof_bytes,
        expected_proof_sha256=manifest.ledger_anchor.inclusion_proof_sha256,
        expected_ledger_id=ledger_id,
        expected_entry_id=parent_entry_id,
        expected_log_id=copied.log_id,
        expected_checkpoint_sha256=hashlib.sha256(copied.raw_old_checkpoint_bytes).hexdigest(),
    )

    receipt_bundle = canonical_classic_receipt_nested_timestamp_payload_v2(
        copied.raw_receipt_bytes,
        nested_bundle,
        copied.raw_nested_signature_bundle_timestamp_token_der,
        manifest_sha256=manifest_sha256,
        policy_envelope_sha256=policy_sha256,
    )
    if receipt_bundle != copied.raw_receipt_timestamp_bundle_bytes:
        raise ValueError("V3 receipt timestamp bundle does not equal the canonical exact receipt-inclusive sidecar")
    receipt_bundle_sha256 = hashlib.sha256(receipt_bundle).hexdigest()
    receipt_token_sha256 = hashlib.sha256(copied.raw_receipt_timestamp_token_der).hexdigest()
    if extract_rfc3161_nonce_from_token_der(copied.raw_receipt_timestamp_token_der) != copied.receipt_timestamp_nonce:
        raise ValueError("V3 receipt timestamp token nonce does not match its provider challenge")

    receipt_entry = _load_canonical_object(
        copied.raw_receipt_ledger_entry_bytes,
        maximum=65_536,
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
        raise ValueError("unsupported V3 receipt timestamp ledger entry schema")
    receipt_entry_id = receipt_entry["entry_id"]
    if receipt_entry["ledger_id"] != ledger_id or type(receipt_entry_id) is not str or not receipt_entry_id:
        raise ValueError("V3 receipt leaf must use the exact ledger and a non-empty entry ID")
    if receipt_entry_id == parent_entry_id or receipt_entry["parent_entry_id"] != parent_entry_id:
        raise ValueError("V3 receipt leaf does not name a distinct exact parent V2 entry")
    if _digest(receipt_entry["parent_entry_sha256"], "V3 parent entry digest") != hashlib.sha256(copied.raw_ledger_entry_bytes).hexdigest():
        raise ValueError("V3 receipt leaf does not bind the exact parent V2 entry bytes")
    if _digest(receipt_entry["parent_checkpoint_sha256"], "V3 parent checkpoint digest") != hashlib.sha256(copied.raw_old_checkpoint_bytes).hexdigest():
        raise ValueError("V3 receipt leaf does not bind the exact parent checkpoint bytes")
    if type(receipt_entry["parent_tree_size"]) is not int or receipt_entry["parent_tree_size"] != copied.old_tree_size:
        raise ValueError("V3 receipt leaf parent tree size does not match the exact parent checkpoint")
    if _digest(receipt_entry["manifest_sha256"], "V3 manifest digest") != manifest_sha256:
        raise ValueError("V3 receipt leaf does not bind the exact manifest bytes")
    if _digest(receipt_entry["receipt_sha256"], "V3 receipt digest") != receipt_sha256:
        raise ValueError("V3 receipt leaf does not bind the exact receipt bytes")
    if _digest(receipt_entry["receipt_timestamp_bundle_sha256"], "V3 receipt bundle digest") != receipt_bundle_sha256:
        raise ValueError("V3 receipt leaf does not commit to the exact receipt-inclusive sidecar")
    if _digest(receipt_entry["receipt_timestamp_token_sha256"], "V3 receipt token digest") != receipt_token_sha256:
        raise ValueError("V3 receipt leaf does not commit to the exact second timestamp token")

    new_checkpoint = _load_canonical_object(
        copied.raw_new_checkpoint_bytes,
        maximum=16_384,
        label="V3 new signed checkpoint",
    )
    _exact_fields(new_checkpoint, checkpoint_fields, "V3 new signed checkpoint")
    if new_checkpoint["schema_version"] != CHECKPOINT_SCHEMA:
        raise ValueError("V3 new checkpoint schema is unsupported")
    if new_checkpoint["log_id"] != copied.log_id or new_checkpoint["key_id"] != copied.log_key_id:
        raise ValueError("V3 new checkpoint identity does not match the provider envelope")
    if type(new_checkpoint["tree_size"]) is not int or new_checkpoint["tree_size"] != copied.new_tree_size:
        raise ValueError("V3 new checkpoint tree size does not match the provider envelope")
    if _digest(new_checkpoint["root_hash"], "V3 new checkpoint root") != copied.new_root_sha256:
        raise ValueError("V3 new checkpoint root does not match the provider envelope")
    leaf_index, _ = _parse_inclusion_proof(
        copied.raw_receipt_inclusion_proof_bytes,
        expected_proof_sha256=hashlib.sha256(copied.raw_receipt_inclusion_proof_bytes).hexdigest(),
        expected_ledger_id=ledger_id,
        expected_entry_id=receipt_entry_id,
        expected_log_id=copied.log_id,
        expected_checkpoint_sha256=hashlib.sha256(copied.raw_new_checkpoint_bytes).hexdigest(),
    )
    if not copied.old_tree_size <= leaf_index < copied.new_tree_size:
        raise ValueError("V3 receipt leaf inclusion index is not a newly appended leaf")

    consistency = _load_canonical_object(
        copied.raw_consistency_proof_bytes,
        maximum=MAX_CONSISTENCY_PROOF_BYTES,
        label="V3 checkpoint consistency proof",
    )
    _exact_fields(
        consistency,
        {
            "schema_version",
            "log_id",
            "old_checkpoint_sha256",
            "new_checkpoint_sha256",
            "old_tree_size",
            "new_tree_size",
            "consistency_path_b64",
        },
        "V3 checkpoint consistency proof",
    )
    if consistency["schema_version"] != CONSISTENCY_PROOF_SCHEMA or consistency["log_id"] != copied.log_id:
        raise ValueError("V3 consistency proof schema or log identity is invalid")
    if _digest(consistency["old_checkpoint_sha256"], "V3 consistency old checkpoint") != hashlib.sha256(copied.raw_old_checkpoint_bytes).hexdigest():
        raise ValueError("V3 consistency proof does not bind the exact parent checkpoint")
    if _digest(consistency["new_checkpoint_sha256"], "V3 consistency new checkpoint") != hashlib.sha256(copied.raw_new_checkpoint_bytes).hexdigest():
        raise ValueError("V3 consistency proof does not bind the exact new checkpoint")
    if consistency["old_tree_size"] != copied.old_tree_size or consistency["new_tree_size"] != copied.new_tree_size:
        raise ValueError("V3 consistency proof tree sizes do not match the provider envelope")
    if type(consistency["consistency_path_b64"]) is not list:
        raise ValueError("V3 consistency path must be an array")
