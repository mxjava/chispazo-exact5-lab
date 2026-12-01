from __future__ import annotations

import base64
import copy
import hashlib
import json
import unittest
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace
from unittest.mock import patch

from origen.classic_receipt_nested_timestamp_v2 import (
    ClassicReceiptNestedTimestampInspectionV2,
    canonical_classic_receipt_nested_timestamp_payload_v2,
)
from origen.independent_trust_adapter import ProvenanceStatus
from origen.nested_signature_bundle_timestamp_v1 import (
    canonical_nested_signature_bundle_timestamp_payload_v1,
)
from origen.transparency_ledger_bundle_verifier_v2 import ENTRY_SCHEMA_V2
from origen.transparency_ledger_verifier_v1 import (
    CHECKPOINT_SCHEMA,
    PROOF_SCHEMA,
    _manifest_commitment_sha256,
)
from origen.transparency_ledger_receipt_timestamp_append_v3 import (
    ENTRY_SCHEMA_V3,
    verify_transparency_ledger_receipt_timestamp_append_v3,
)
from test_custody_ledger_witness_integration_v1 import _build_case
from test_physical_evidence_manifest_v1 import encode
from test_rfc3161_tsa_verifier_v1 import _token
from test_transparency_checkpoint_consistency_v1 import (
    CONSISTENCY_PROOF_SCHEMA,
    NOW,
    consistency_path,
    signed_checkpoint,
)
from test_transparency_ledger_verifier_v1 import (
    CHECKPOINT_DOMAIN,
    LOG_ID as LEDGER_LOG_ID,
    LOG_KEY_ID,
    canonical,
    inclusion_path,
    sha,
    tree_hash,
)

PRE_CLOSE = datetime(2026, 11, 23, 2, 59, 50, tzinfo=timezone.utc)
RECEIPT_BYTES = b"synthetic-exact-root-signed-receipt"
RECEIPT_TOKEN = b"synthetic-receipt-inclusive-rfc3161-token"
RECEIPT_NONCE = 88092
NESTED_NONCE = 88091


def _receipt_timestamp_inspection(
    *,
    receipt_bytes: bytes,
    manifest_bytes: bytes,
    policy_bytes: bytes,
    nested_bundle_bytes: bytes,
    nested_token_der: bytes,
    receipt_bundle_bytes: bytes,
    receipt_token_der: bytes,
):
    return ClassicReceiptNestedTimestampInspectionV2(
        receipt_sha256=sha(receipt_bytes),
        nested_bundle_sha256=sha(nested_bundle_bytes),
        nested_timestamp_token_sha256=sha(nested_token_der),
        receipt_timestamp_bundle_sha256=sha(receipt_bundle_bytes),
        receipt_timestamp_token_sha256=sha(receipt_token_der),
        policy_envelope_sha256=sha(policy_bytes),
        manifest_sha256=sha(manifest_bytes),
        policy_sequence=7,
        nested_timestamp=SimpleNamespace(
            accuracy_upper_bound_utc=PRE_CLOSE + timedelta(milliseconds=250)
        ),
        receipt_timestamp=SimpleNamespace(
            token_sha256=sha(receipt_token_der),
            message_imprint_hex=sha(receipt_bundle_bytes),
        ),
        receipt_claimed_signed_at_utc=PRE_CLOSE,
        receipt_timestamp_accuracy_lower_bound_utc=(
            PRE_CLOSE + timedelta(seconds=4, milliseconds=900)
        ),
        receipt_timestamp_accuracy_upper_bound_utc=(
            PRE_CLOSE + timedelta(seconds=5, milliseconds=100)
        ),
        receipt_existence_preclose_verified=True,
        provenance_status=ProvenanceStatus.BLOCKED_PROVENANCE,
        status="RECEIPT_AND_NESTED_EVIDENCE_TIMESTAMPED_NOT_AUTHENTICATED",
        remaining_blockers=("SYNTHETIC_RECEIPT_TIMESTAMP_FIXTURE",),
    )


def build_append_case(
    *,
    old_checkpoint_time: str = "2026-11-23T02:59:52Z",
    new_checkpoint_time: str = "2026-11-23T03:20:00Z",
    receipt_leaf_index: int | None = None,
    leaf_overrides: dict | None = None,
):
    data, old_ledger, _, _ = _build_case()
    raw_manifest_before_proof = old_ledger["manifest_bytes"]
    nested_bundle_bytes = canonical_nested_signature_bundle_timestamp_payload_v1(
        raw_manifest_before_proof,
        data["signed_policy_envelope_bytes"],
        data["artifact_bytes_by_sha256"],
        data["signature_bytes_by_sha256"],
    )
    nested_token_der, tsa_root = _token(
        data=nested_bundle_bytes,
        nonce=NESTED_NONCE,
        gen_time=PRE_CLOSE,
        accuracy={"millis": 250},
    )

    document = copy.deepcopy(old_ledger["document"])
    manifest_commitment = _manifest_commitment_sha256(raw_manifest_before_proof)
    artifact_sha256s = sorted(item["sha256"] for item in document["artifacts"])
    parent_entry = {
        "schema_version": ENTRY_SCHEMA_V2,
        "ledger_id": document["ledger_anchor"]["ledger_id"],
        "entry_id": document["ledger_anchor"]["entry_id"],
        "manifest_commitment_sha256": manifest_commitment,
        "artifact_sha256s": artifact_sha256s,
        "timestamp_bundle_sha256": sha(nested_bundle_bytes),
        "timestamp_token_sha256": sha(nested_token_der),
    }
    parent_entry_bytes = canonical(parent_entry)
    parent_leaves = list(old_ledger["leaves"])
    parent_leaves[1] = parent_entry_bytes
    parent_checkpoint, parent_checkpoint_bytes = signed_checkpoint(
        old_ledger["log_private"],
        parent_leaves,
        issued_at=old_checkpoint_time,
    )
    parent_entry_id = document["ledger_anchor"]["entry_id"]
    parent_proof = {
        "schema_version": PROOF_SCHEMA,
        "ledger_id": document["ledger_anchor"]["ledger_id"],
        "entry_id": parent_entry_id,
        "log_id": LEDGER_LOG_ID,
        "leaf_index": 1,
        "checkpoint_sha256": sha(parent_checkpoint_bytes),
        "audit_path_b64": [
            base64.b64encode(node).decode("ascii")
            for node in inclusion_path(1, parent_leaves)
        ],
    }
    parent_proof_bytes = canonical(parent_proof)
    document["ledger_anchor"]["inclusion_proof_sha256"] = sha(parent_proof_bytes)
    raw_manifest_bytes = encode(document)

    # V1's canonical sidecar intentionally excludes only the manifest's proof
    # digest, so its bytes are stable when the parent proof is installed.
    rebuilt_nested_bundle = canonical_nested_signature_bundle_timestamp_payload_v1(
        raw_manifest_bytes,
        data["signed_policy_envelope_bytes"],
        data["artifact_bytes_by_sha256"],
        data["signature_bytes_by_sha256"],
    )
    if rebuilt_nested_bundle != nested_bundle_bytes:
        raise AssertionError("parent V2 timestamp sidecar changed after proof binding")

    receipt_timestamp_bundle_bytes = (
        canonical_classic_receipt_nested_timestamp_payload_v2(
            RECEIPT_BYTES,
            nested_bundle_bytes,
            nested_token_der,
            manifest_sha256=sha(raw_manifest_bytes),
            policy_envelope_sha256=sha(data["signed_policy_envelope_bytes"]),
        )
    )
    receipt_timestamp_inspection = _receipt_timestamp_inspection(
        receipt_bytes=RECEIPT_BYTES,
        manifest_bytes=raw_manifest_bytes,
        policy_bytes=data["signed_policy_envelope_bytes"],
        nested_bundle_bytes=nested_bundle_bytes,
        nested_token_der=nested_token_der,
        receipt_bundle_bytes=receipt_timestamp_bundle_bytes,
        receipt_token_der=RECEIPT_TOKEN,
    )

    receipt_entry_id = f"{parent_entry_id}.receipt-v3"
    receipt_entry = {
        "schema_version": ENTRY_SCHEMA_V3,
        "ledger_id": document["ledger_anchor"]["ledger_id"],
        "entry_id": receipt_entry_id,
        "parent_entry_id": parent_entry_id,
        "parent_entry_sha256": sha(parent_entry_bytes),
        "parent_checkpoint_sha256": sha(parent_checkpoint_bytes),
        "parent_tree_size": len(parent_leaves),
        "manifest_sha256": sha(raw_manifest_bytes),
        "receipt_sha256": sha(RECEIPT_BYTES),
        "receipt_timestamp_bundle_sha256": sha(receipt_timestamp_bundle_bytes),
        "receipt_timestamp_token_sha256": sha(RECEIPT_TOKEN),
    }
    if leaf_overrides:
        receipt_entry.update(leaf_overrides)
    receipt_entry_bytes = canonical(receipt_entry)

    new_leaves = [*parent_leaves, receipt_entry_bytes]
    new_checkpoint, new_checkpoint_bytes = signed_checkpoint(
        old_ledger["log_private"],
        new_leaves,
        issued_at=new_checkpoint_time,
    )
    actual_leaf_index = (
        len(parent_leaves) if receipt_leaf_index is None else receipt_leaf_index
    )
    receipt_proof = {
        "schema_version": PROOF_SCHEMA,
        "ledger_id": document["ledger_anchor"]["ledger_id"],
        "entry_id": receipt_entry_id,
        "log_id": LEDGER_LOG_ID,
        "leaf_index": actual_leaf_index,
        "checkpoint_sha256": sha(new_checkpoint_bytes),
        "audit_path_b64": [
            base64.b64encode(node).decode("ascii")
            for node in inclusion_path(actual_leaf_index, new_leaves)
        ],
    }
    receipt_proof_bytes = canonical(receipt_proof)

    consistency = {
        "schema_version": CONSISTENCY_PROOF_SCHEMA,
        "log_id": LEDGER_LOG_ID,
        "old_checkpoint_sha256": sha(parent_checkpoint_bytes),
        "new_checkpoint_sha256": sha(new_checkpoint_bytes),
        "old_tree_size": len(parent_leaves),
        "new_tree_size": len(new_leaves),
        "consistency_path_b64": [
            base64.b64encode(node).decode("ascii")
            for node in consistency_path(len(parent_leaves), new_leaves, True)
        ],
    }
    consistency_bytes = canonical(consistency)

    kwargs = {
        "original_receipt_bytes": RECEIPT_BYTES,
        "raw_manifest_bytes": raw_manifest_bytes,
        "raw_parent_ledger_entry_bytes": parent_entry_bytes,
        "raw_parent_inclusion_proof_bytes": parent_proof_bytes,
        "raw_parent_checkpoint_bytes": parent_checkpoint_bytes,
        "raw_timestamp_bundle_bytes": nested_bundle_bytes,
        "nested_timestamp_token_der": nested_token_der,
        "raw_receipt_timestamp_bundle_bytes": receipt_timestamp_bundle_bytes,
        "receipt_timestamp_token_der": RECEIPT_TOKEN,
        "raw_receipt_ledger_entry_bytes": receipt_entry_bytes,
        "raw_receipt_inclusion_proof_bytes": receipt_proof_bytes,
        "raw_new_checkpoint_bytes": new_checkpoint_bytes,
        "raw_consistency_proof_bytes": consistency_bytes,
        "signed_policy_envelope_bytes": data["signed_policy_envelope_bytes"],
        "artifact_bytes_by_sha256": data["artifact_bytes_by_sha256"],
        "signature_bytes_by_sha256": data["signature_bytes_by_sha256"],
        "pinned_log_public_key_bytes": old_ledger["log_public"],
        "expected_log_id": LEDGER_LOG_ID,
        "expected_log_key_id": LOG_KEY_ID,
        "minimum_parent_tree_size": len(parent_leaves),
        "minimum_new_tree_size": len(new_leaves),
        "pinned_root_public_key_bytes": data["pinned_root_public_key_bytes"],
        "expected_root_key_id": data["expected_root_key_id"],
        "minimum_policy_sequence": data["minimum_policy_sequence"],
        "pinned_tsa_root_certificate_der": tsa_root,
        "expected_tsa_root_sha256": sha(tsa_root),
        "expected_tsa_policy_oid": "1.2.3.4.5",
        "expected_nested_nonce": NESTED_NONCE,
        "expected_receipt_nonce": RECEIPT_NONCE,
        "verification_time": NOW,
    }
    return {
        "kwargs": kwargs,
        "inspection": receipt_timestamp_inspection,
        "parent_tree_size": len(parent_leaves),
        "receipt_leaf_index": actual_leaf_index,
        "manifest_sha256": sha(raw_manifest_bytes),
        "receipt_entry": receipt_entry,
        "parent_entry": parent_entry,
        "parent_entry_bytes": parent_entry_bytes,
        "parent_proof_bytes": parent_proof_bytes,
        "parent_checkpoint": parent_checkpoint,
        "parent_checkpoint_bytes": parent_checkpoint_bytes,
        "new_checkpoint": new_checkpoint,
        "old_ledger": old_ledger,
    }


class StatefulTimezone(tzinfo):
    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return timedelta(0)

    def dst(self, dt):
        return timedelta(0)


class TransparencyLedgerReceiptTimestampAppendV3Tests(unittest.TestCase):
    def invoke(self, case=None, **overrides):
        case = build_append_case() if case is None else case
        kwargs = dict(case["kwargs"])
        kwargs.update(overrides)
        with patch(
            "origen.transparency_ledger_receipt_timestamp_append_v3.verify_classic_receipt_nested_timestamp_v2",
            return_value=case["inspection"],
        ) as timestamp_verifier:
            result = verify_transparency_ledger_receipt_timestamp_append_v3(**kwargs)
        return result, timestamp_verifier

    def test_receipt_timestamp_is_committed_in_a_distinct_append_only_v3_leaf(self):
        case = build_append_case()
        result, timestamp_verifier = self.invoke(case)
        timestamp_verifier.assert_called_once()
        self.assertIs(
            timestamp_verifier.call_args.args[0],
            case["kwargs"]["original_receipt_bytes"],
        )
        self.assertIs(
            timestamp_verifier.call_args.args[1],
            case["kwargs"]["raw_manifest_bytes"],
        )
        self.assertIs(
            timestamp_verifier.call_args.args[5],
            case["kwargs"]["nested_timestamp_token_der"],
        )
        self.assertIs(
            timestamp_verifier.call_args.args[6],
            case["kwargs"]["receipt_timestamp_token_der"],
        )
        self.assertTrue(result.parent_inclusion.inclusion_verified)
        self.assertTrue(result.receipt_timestamp_entry_inclusion_verified)
        self.assertTrue(result.receipt_timestamp_bundle_bytes_verified)
        self.assertTrue(result.receipt_timestamp_token_digest_committed)
        self.assertTrue(result.receipt_timestamp_bundle_digest_committed)
        self.assertEqual(result.parent_tree_size, case["parent_tree_size"])
        self.assertEqual(result.receipt_leaf_index, case["receipt_leaf_index"])
        self.assertGreaterEqual(result.receipt_leaf_index, result.parent_tree_size)
        self.assertGreater(result.new_tree_size, result.parent_tree_size)
        self.assertEqual(result.manifest_sha256, case["manifest_sha256"])
        self.assertEqual(
            result.receipt_timestamp_bundle_sha256,
            sha(case["kwargs"]["raw_receipt_timestamp_bundle_bytes"]),
        )
        self.assertEqual(
            result.receipt_timestamp_token_sha256,
            sha(case["kwargs"]["receipt_timestamp_token_der"]),
        )
        self.assertEqual(
            result.append_only_continuity_status,
            "CONSISTENCY_VERIFIED_RECEIPT_TIMESTAMP_LEAF_APPENDED",
        )
        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)

    def test_receipt_timestamp_sidecar_must_be_rebuilt_from_exact_original_bytes(self):
        case = build_append_case()
        kwargs = dict(case["kwargs"])
        kwargs["raw_receipt_timestamp_bundle_bytes"] += b"tampered"
        with patch(
            "origen.transparency_ledger_receipt_timestamp_append_v3.verify_classic_receipt_nested_timestamp_v2"
        ) as timestamp_verifier:
            with self.assertRaisesRegex(ValueError, "do not equal the canonical receipt-inclusive sidecar"):
                verify_transparency_ledger_receipt_timestamp_append_v3(**kwargs)
        timestamp_verifier.assert_not_called()

    def test_v3_leaf_cannot_substitute_receipt_timestamp_bundle_digest(self):
        case = build_append_case(
            leaf_overrides={"receipt_timestamp_bundle_sha256": "0" * 64}
        )
        with patch(
            "origen.transparency_ledger_receipt_timestamp_append_v3.verify_classic_receipt_nested_timestamp_v2"
        ) as timestamp_verifier:
            with self.assertRaisesRegex(ValueError, "does not commit to the exact receipt-inclusive bundle"):
                verify_transparency_ledger_receipt_timestamp_append_v3(**case["kwargs"])
        timestamp_verifier.assert_not_called()

    def test_v3_leaf_cannot_substitute_second_timestamp_token_digest(self):
        case = build_append_case(
            leaf_overrides={"receipt_timestamp_token_sha256": "f" * 64}
        )
        with patch(
            "origen.transparency_ledger_receipt_timestamp_append_v3.verify_classic_receipt_nested_timestamp_v2"
        ) as timestamp_verifier:
            with self.assertRaisesRegex(ValueError, "does not commit to the exact receipt timestamp token"):
                verify_transparency_ledger_receipt_timestamp_append_v3(**case["kwargs"])
        timestamp_verifier.assert_not_called()

    def test_v3_leaf_must_bind_the_exact_parent_v2_entry_and_checkpoint(self):
        case = build_append_case(
            leaf_overrides={"parent_entry_sha256": "a" * 64}
        )
        with patch(
            "origen.transparency_ledger_receipt_timestamp_append_v3.verify_classic_receipt_nested_timestamp_v2"
        ) as timestamp_verifier:
            with self.assertRaisesRegex(ValueError, "parent V2 entry digest"):
                verify_transparency_ledger_receipt_timestamp_append_v3(**case["kwargs"])
        timestamp_verifier.assert_not_called()

    def test_receipt_leaf_must_be_newly_appended_after_the_parent_tree(self):
        case = build_append_case(receipt_leaf_index=1)
        with patch(
            "origen.transparency_ledger_receipt_timestamp_append_v3.verify_classic_receipt_nested_timestamp_v2"
        ) as timestamp_verifier:
            with self.assertRaisesRegex(ValueError, "must be appended after the parent tree"):
                verify_transparency_ledger_receipt_timestamp_append_v3(**case["kwargs"])
        timestamp_verifier.assert_not_called()

    def test_new_checkpoint_must_postdate_receipt_timestamp_accuracy_upper_bound(self):
        case = build_append_case(new_checkpoint_time="2026-11-23T02:59:55Z")
        with patch(
            "origen.transparency_ledger_receipt_timestamp_append_v3.verify_classic_receipt_nested_timestamp_v2",
            return_value=case["inspection"],
        ):
            with self.assertRaisesRegex(ValueError, "strictly later than the receipt timestamp accuracy upper bound"):
                verify_transparency_ledger_receipt_timestamp_append_v3(**case["kwargs"])

    def test_append_leaf_does_not_rewrite_the_manifest_or_parent_v2_proof(self):
        case = build_append_case()
        original_manifest = case["kwargs"]["raw_manifest_bytes"]
        result, _ = self.invoke(case)
        self.assertEqual(result.manifest_sha256, sha(original_manifest))
        self.assertEqual(
            result.parent_inclusion.inclusion_proof_sha256,
            sha(case["kwargs"]["raw_parent_inclusion_proof_bytes"]),
        )
        self.assertNotEqual(
            case["receipt_entry"]["entry_id"],
            case["receipt_entry"]["parent_entry_id"],
        )

    def test_timestamp_verifier_result_must_bind_the_exact_receipt_and_sidecar(self):
        case = build_append_case()
        wrong = copy.copy(case["inspection"])
        object.__setattr__(wrong, "receipt_sha256", "0" * 64)
        with patch(
            "origen.transparency_ledger_receipt_timestamp_append_v3.verify_classic_receipt_nested_timestamp_v2",
            return_value=wrong,
        ):
            with self.assertRaisesRegex(RuntimeError, "did not bind the exact receipt bytes"):
                verify_transparency_ledger_receipt_timestamp_append_v3(**case["kwargs"])

    def test_original_stateful_timezone_is_sampled_once_at_composition_boundary(self):
        case = build_append_case()
        zone = StatefulTimezone()
        kwargs = dict(case["kwargs"])
        kwargs["verification_time"] = datetime(
            2026, 11, 24, 20, 0, tzinfo=zone
        )
        with patch(
            "origen.transparency_ledger_receipt_timestamp_append_v3.verify_classic_receipt_nested_timestamp_v2",
            return_value=case["inspection"],
        ):
            verify_transparency_ledger_receipt_timestamp_append_v3(**kwargs)
        self.assertEqual(zone.calls, 1)


if __name__ == "__main__":
    unittest.main()
