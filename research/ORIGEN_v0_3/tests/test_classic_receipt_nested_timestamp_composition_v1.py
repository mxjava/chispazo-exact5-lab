from __future__ import annotations

import hashlib
import unittest
from datetime import datetime, timedelta, tzinfo, timezone
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

from origen.classic_receipt_nested_timestamp_composition_v1 import (
    verify_classic_receipt_with_nested_timestamp_v1,
)
from origen.independent_trust_adapter import ProvenanceStatus


NOW = datetime(2026, 11, 28, 22, 0, tzinfo=timezone.utc)
CLOSE = "2026-11-29T03:00:00Z"  # 21:00 America/Mexico_City on 28-Nov
RECEIPT_BYTES = b"synthetic-canonical-receipt"
MANIFEST_BYTES = b"synthetic-canonical-manifest"
POLICY_BYTES = b"synthetic-canonical-v3-policy"
TOKEN_BYTES = b"synthetic-rfc3161-token"
ARTIFACT = b"synthetic-acta"
ARTIFACT_DIGEST = hashlib.sha256(ARTIFACT).hexdigest()
MANIFEST_DIGEST = hashlib.sha256(MANIFEST_BYTES).hexdigest()
POLICY_DIGEST = hashlib.sha256(POLICY_BYTES).hexdigest()


def make_case():
    target = SimpleNamespace(
        modality="CLASSIC",
        contest_id="12402",
        draw_close_at_utc=CLOSE,
    )
    receipt = SimpleNamespace(
        raw_sha256=hashlib.sha256(RECEIPT_BYTES).hexdigest(),
        target=target,
        artifacts=(
            SimpleNamespace(
                artifact_type="PHYSICAL-EVIDENCE-MANIFEST",
                sha256=MANIFEST_DIGEST,
                byte_length=len(MANIFEST_BYTES),
                contest_id="12402",
            ),
            SimpleNamespace(
                artifact_type="DRAW-ACTA",
                sha256=ARTIFACT_DIGEST,
                byte_length=len(ARTIFACT),
                contest_id="12402",
            ),
        ),
        attestation=SimpleNamespace(
            signed_at_utc="2026-11-28T20:55:00Z",
        ),
    )
    manifest = SimpleNamespace(
        target=target,
        artifacts=(
            SimpleNamespace(
                artifact_type="DRAW-ACTA",
                sha256=ARTIFACT_DIGEST,
                byte_length=len(ARTIFACT),
                contest_id="12402",
            ),
        ),
    )
    policy = SimpleNamespace(
        policy=SimpleNamespace(policy_version="synthetic-v3", issuer_keys=()),
        envelope_sha256=POLICY_DIGEST,
        policy_sequence=7,
    )
    verified_receipt = SimpleNamespace(
        receipt=receipt,
        signed_payload_sha256="a" * 64,
        verified_issuer_id="synthetic-receipt-issuer",
        verified_key_id="synthetic-receipt-key",
    )
    timestamp = SimpleNamespace(
        provenance_status=ProvenanceStatus.BLOCKED_PROVENANCE,
        manifest_sha256=MANIFEST_DIGEST,
        policy_envelope_sha256=POLICY_DIGEST,
        accuracy_upper_bound_utc=datetime(2026, 11, 29, 2, 59, 59, tzinfo=timezone.utc),
        classic_draw_close_at_utc=datetime(2026, 11, 29, 3, 0, tzinfo=timezone.utc),
        remaining_blockers=("SYNTHETIC_TSA_ONLY",),
    )
    return receipt, manifest, policy, verified_receipt, timestamp


class StatefulTimezone(tzinfo):
    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return timedelta(0)

    def dst(self, dt):
        return timedelta(0)


class ClassicReceiptTimestampCompositionTests(unittest.TestCase):
    def invoke(self, **overrides):
        receipt, manifest, policy, verified_receipt, timestamp = make_case()
        args = {
            "original_receipt_bytes": RECEIPT_BYTES,
            "original_manifest_bytes": MANIFEST_BYTES,
            "signed_policy_envelope_bytes": POLICY_BYTES,
            "artifact_bytes_by_sha256": {ARTIFACT_DIGEST: ARTIFACT},
            "signature_bytes_by_sha256": {},
            "timestamp_token_der": TOKEN_BYTES,
            "pinned_root_public_key_bytes": b"r" * 32,
            "expected_root_key_id": "synthetic-root",
            "minimum_policy_sequence": 7,
            "pinned_tsa_root_certificate_der": b"synthetic-tsa-root",
            "expected_tsa_root_sha256": "b" * 64,
            "expected_tsa_policy_oid": "1.2.3.4",
            "expected_nonce": 9,
            "verification_time": NOW,
        }
        args.update(overrides)
        with (
            patch(
                "origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_receipt",
                return_value=receipt,
            ) as parse_receipt,
            patch(
                "origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_physical_manifest",
                return_value=manifest,
            ) as parse_manifest,
            patch(
                "origen.classic_receipt_nested_timestamp_composition_v1.verify_signed_trust_policy_v3",
                return_value=policy,
            ) as verify_policy,
            patch(
                "origen.classic_receipt_nested_timestamp_composition_v1.verify_receipt_attestation",
                return_value=verified_receipt,
            ) as verify_receipt,
            patch(
                "origen.classic_receipt_nested_timestamp_composition_v1.verify_nested_signature_bundle_timestamp_v1",
                return_value=timestamp,
            ) as verify_timestamp,
            patch(
                "origen.classic_receipt_nested_timestamp_composition_v1.verify_independent_provenance",
                return_value=ProvenanceStatus.BLOCKED_PROVENANCE,
            ) as provenance_gate,
        ):
            result = verify_classic_receipt_with_nested_timestamp_v1(**args)
        return result, (parse_receipt, parse_manifest, verify_policy, verify_receipt, verify_timestamp, provenance_gate)

    def test_success_verifies_same_v3_policy_receipt_timestamp_then_final_gate(self):
        result, mocks = self.invoke()
        parse_receipt, parse_manifest, verify_policy, verify_receipt, verify_timestamp, gate = mocks
        self.assertEqual(
            [mock.call_count for mock in mocks],
            [1, 1, 1, 1, 1, 1],
        )
        verify_receipt.assert_called_once_with(
            RECEIPT_BYTES, verify_policy.return_value.policy, verification_time=NOW
        )
        verify_timestamp.assert_called_once()
        self.assertIs(verify_timestamp.call_args.args[0], MANIFEST_BYTES)
        self.assertIs(verify_timestamp.call_args.args[1], POLICY_BYTES)
        gate.assert_called_once_with(RECEIPT_BYTES)
        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)
        self.assertEqual(
            result.receipt_existence_by_timestamp_status,
            "NOT_PROVEN_RECEIPT_BYTES_NOT_IN_TIMESTAMPED_BUNDLE",
        )
        self.assertIn(
            "RECEIPT_BYTES_NOT_INCLUDED_IN_NESTED_SIGNATURE_RFC3161_BUNDLE",
            result.remaining_blockers,
        )

    def test_receipt_signature_failure_prevents_timestamp_and_public_gate(self):
        receipt, manifest, policy, _, _ = make_case()
        with (
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_receipt_attestation", side_effect=ValueError("bad receipt signature")),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_nested_signature_bundle_timestamp_v1") as timestamp_verifier,
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_independent_provenance") as gate,
        ):
            with self.assertRaisesRegex(ValueError, "bad receipt signature"):
                verify_classic_receipt_with_nested_timestamp_v1(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES, {ARTIFACT_DIGEST: ARTIFACT}, {},
                    TOKEN_BYTES, pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid="1.2.3.4",
                    expected_nonce=9, verification_time=NOW,
                )
        timestamp_verifier.assert_not_called()
        gate.assert_not_called()

    def test_manifest_or_receipt_target_substitution_is_rejected_before_timestamp(self):
        receipt, manifest, policy, verified_receipt, _ = make_case()
        manifest.target = SimpleNamespace(
            modality="CLASSIC", contest_id="12403", draw_close_at_utc=CLOSE
        )
        with (
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_receipt_attestation", return_value=verified_receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_nested_signature_bundle_timestamp_v1") as timestamp_verifier,
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_independent_provenance") as gate,
        ):
            with self.assertRaisesRegex(ValueError, "contest IDs differ"):
                verify_classic_receipt_with_nested_timestamp_v1(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES, {ARTIFACT_DIGEST: ARTIFACT}, {},
                    TOKEN_BYTES, pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid="1.2.3.4",
                    expected_nonce=9, verification_time=NOW,
                )
        timestamp_verifier.assert_not_called()
        gate.assert_not_called()

    def test_de_las_tres_1500_close_is_rejected(self):
        receipt, manifest, policy, verified_receipt, _ = make_case()
        receipt.target.draw_close_at_utc = "2026-11-28T21:00:00Z"
        manifest.target.draw_close_at_utc = "2026-11-28T21:00:00Z"
        with (
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_receipt_attestation", return_value=verified_receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_nested_signature_bundle_timestamp_v1") as timestamp_verifier,
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_independent_provenance") as gate,
        ):
            with self.assertRaisesRegex(ValueError, "exactly 21:00"):
                verify_classic_receipt_with_nested_timestamp_v1(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES, {ARTIFACT_DIGEST: ARTIFACT}, {},
                    TOKEN_BYTES, pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid="1.2.3.4",
                    expected_nonce=9, verification_time=NOW,
                )
        timestamp_verifier.assert_not_called()
        gate.assert_not_called()

    def test_duplicate_receipt_artifact_types_are_rejected(self):
        receipt, manifest, policy, verified_receipt, _ = make_case()
        receipt.artifacts = receipt.artifacts + (receipt.artifacts[-1],)
        with (
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_receipt_attestation", return_value=verified_receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_nested_signature_bundle_timestamp_v1") as timestamp_verifier,
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_independent_provenance") as gate,
        ):
            with self.assertRaisesRegex(ValueError, "duplicate artifact types"):
                verify_classic_receipt_with_nested_timestamp_v1(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES, {ARTIFACT_DIGEST: ARTIFACT}, {},
                    TOKEN_BYTES, pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid="1.2.3.4",
                    expected_nonce=9, verification_time=NOW,
                )
        timestamp_verifier.assert_not_called()
        gate.assert_not_called()

    def test_timestamp_failure_prevents_public_gate(self):
        receipt, manifest, policy, verified_receipt, _ = make_case()
        with (
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_receipt_attestation", return_value=verified_receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_nested_signature_bundle_timestamp_v1", side_effect=ValueError("bad TSA token")),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_independent_provenance") as gate,
        ):
            with self.assertRaisesRegex(ValueError, "bad TSA token"):
                verify_classic_receipt_with_nested_timestamp_v1(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES, {ARTIFACT_DIGEST: ARTIFACT}, {},
                    TOKEN_BYTES, pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid="1.2.3.4",
                    expected_nonce=9, verification_time=NOW,
                )
        gate.assert_not_called()

    def test_unexpected_public_gate_status_is_rejected(self):
        receipt, manifest, policy, verified_receipt, timestamp = make_case()
        with (
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_receipt_attestation", return_value=verified_receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_nested_signature_bundle_timestamp_v1", return_value=timestamp),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_independent_provenance", return_value="BLOCKED_PROVENANCE"),
        ):
            with self.assertRaisesRegex(RuntimeError, "unexpected status"):
                verify_classic_receipt_with_nested_timestamp_v1(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES, {ARTIFACT_DIGEST: ARTIFACT}, {},
                    TOKEN_BYTES, pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid="1.2.3.4",
                    expected_nonce=9, verification_time=NOW,
                )

    def test_stateful_caller_timezone_is_sampled_once(self):
        receipt, manifest, policy, verified_receipt, timestamp = make_case()
        tz = StatefulTimezone()
        caller_time = datetime(2026, 11, 28, 22, 0, tzinfo=tz)
        with (
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_signed_trust_policy_v3", return_value=policy) as policy_verify,
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_receipt_attestation", return_value=verified_receipt) as receipt_verify,
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_nested_signature_bundle_timestamp_v1", return_value=timestamp) as timestamp_verify,
            patch("origen.classic_receipt_nested_timestamp_composition_v1.verify_independent_provenance", return_value=ProvenanceStatus.BLOCKED_PROVENANCE),
        ):
            verify_classic_receipt_with_nested_timestamp_v1(
                RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES, {ARTIFACT_DIGEST: ARTIFACT}, {},
                TOKEN_BYTES, pinned_root_public_key_bytes=b"r" * 32,
                expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid="1.2.3.4",
                expected_nonce=9, verification_time=caller_time,
            )
        self.assertEqual(tz.calls, 1)
        self.assertEqual(policy_verify.call_args.kwargs["verification_time"].tzinfo, timezone.utc)
        self.assertEqual(receipt_verify.call_args.kwargs["verification_time"].tzinfo, timezone.utc)
        self.assertEqual(timestamp_verify.call_args.kwargs["verification_time"].tzinfo, timezone.utc)


if __name__ == "__main__":
    unittest.main()
