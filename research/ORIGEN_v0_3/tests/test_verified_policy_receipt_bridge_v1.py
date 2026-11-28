"""Adversarial tests for the signed-policy to receipt-verification bridge.

All signing keys and receipts in this module are synthetic test fixtures.
"""
from __future__ import annotations

import base64
import copy
import json
import inspect
import unittest
from unittest.mock import patch
from datetime import datetime, timedelta, timezone, tzinfo

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from origen.independent_trust_adapter import (
    INDEPENDENT_TRUST_BACKEND_NOT_PROVISIONED,
    ProvenanceStatus,
    inspect_independent_provenance_with_policy,
    inspect_independent_provenance_with_signed_policy,
    verify_independent_provenance,
)
from origen.trust_policy_envelope_v1 import (
    SCHEMA_VERSION,
    VerifiedTrustPolicy,
    verify_receipt_attestation_with_verified_policy,
    verify_signed_trust_policy,
)
from origen.trust_verifier_v1 import CryptographicallyVerifiedReceipt
from origen.trust_receipt_v1 import MAX_TRUST_RECEIPT_BYTES
from test_trust_verifier_v1 import signed_receipt


NOW = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def signed_policy_for_issuer(issuer_public_bytes):
    root = Ed25519PrivateKey.generate()
    document = {
        "schema_version": SCHEMA_VERSION,
        "policy_version": "policy-2026-11",
        "policy_sequence": 7,
        "issuer_id": "policy-authority",
        "root_key_id": "offline-root-2026",
        "issued_at_utc": "2026-11-24T10:00:00Z",
        "not_before_utc": "2026-11-24T11:00:00Z",
        "expires_at_utc": "2026-12-01T00:00:00Z",
        "issuer_keys": [{
            "issuer_id": "independent-verifier",
            "key_id": "verifier-key-1",
            "public_key_b64": base64.b64encode(issuer_public_bytes).decode("ascii"),
            "valid_from_utc": "2026-01-01T00:00:00Z",
            "valid_until_utc": "2027-01-01T00:00:00Z",
            "revoked": False,
        }],
        "signature": {"algorithm": "ed25519", "signature_b64": ""},
    }
    unsigned = dict(document)
    unsigned.pop("signature")
    document["signature"]["signature_b64"] = base64.b64encode(
        root.sign(canonical(unsigned))
    ).decode("ascii")
    root_public = root.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return canonical(document), root_public


def signed_policy_context():
    receipt_bytes, issuer_public, _ = signed_receipt()
    policy_bytes, root_public = signed_policy_for_issuer(issuer_public)
    verified_policy = verify_signed_trust_policy(
        policy_bytes,
        pinned_root_public_key_bytes=root_public,
        expected_root_key_id="offline-root-2026",
        minimum_policy_sequence=7,
        verification_time=NOW,
    )
    return receipt_bytes, policy_bytes, root_public, verified_policy


def verified_context():
    receipt_bytes, _, root_public, verified_policy = signed_policy_context()
    return receipt_bytes, root_public, verified_policy


class TestVerifiedPolicyReceiptBridgeV1(unittest.TestCase):
    def verify(self, receipt_bytes, root_public, verified_policy, **overrides):
        kwargs = {
            "pinned_root_public_key_bytes": root_public,
            "expected_root_key_id": "offline-root-2026",
            "minimum_policy_sequence": 7,
            "verification_time": NOW,
        }
        kwargs.update(overrides)
        return verify_receipt_attestation_with_verified_policy(
            receipt_bytes, verified_policy, **kwargs
        )

    def test_signed_policy_bridges_to_root_receipt_attestation(self):
        receipt_bytes, root_public, verified_policy = verified_context()
        result = self.verify(receipt_bytes, root_public, verified_policy)
        self.assertIs(type(result), CryptographicallyVerifiedReceipt)
        self.assertEqual(result.verified_issuer_id, "independent-verifier")
        self.assertEqual(result.verified_key_id, "verifier-key-1")
        self.assertEqual(result.receipt.target.contest_id, "12389")

    def test_integrated_provenance_inspection_stays_blocked_after_root_signature_passes(self):
        receipt_bytes, root_public, verified_policy = verified_context()
        result = inspect_independent_provenance_with_policy(
            receipt_bytes,
            verified_policy,
            pinned_root_public_key_bytes=root_public,
            expected_root_key_id="offline-root-2026",
            minimum_policy_sequence=7,
            verification_time=NOW,
        )
        self.assertIs(type(result.root_attestation), CryptographicallyVerifiedReceipt)
        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)
        self.assertEqual(
            result.blocking_reason,
            INDEPENDENT_TRUST_BACKEND_NOT_PROVISIONED,
        )
        # The original public boundary still cannot issue an authenticated status.
        self.assertIs(
            verify_independent_provenance(receipt_bytes),
            ProvenanceStatus.BLOCKED_PROVENANCE,
        )

    def test_verified_policy_cannot_be_constructed_with_public_initializer(self):
        with self.assertRaisesRegex(TypeError, "created only by verify_signed_trust_policy"):
            VerifiedTrustPolicy()

    def test_object_without_verifier_marker_is_rejected(self):
        receipt_bytes, root_public, _ = verified_context()
        forged = object.__new__(VerifiedTrustPolicy)
        with self.assertRaisesRegex(ValueError, "not created by verify_signed_trust_policy"):
            self.verify(receipt_bytes, root_public, forged)

    def test_current_root_public_key_pin_is_rechecked(self):
        receipt_bytes, _, verified_policy = verified_context()
        with self.assertRaisesRegex(ValueError, "does not match current deployment pin"):
            self.verify(receipt_bytes, b"x" * 32, verified_policy)

    def test_current_root_key_identifier_is_rechecked(self):
        receipt_bytes, root_public, verified_policy = verified_context()
        with self.assertRaisesRegex(ValueError, "does not match current deployment pin"):
            self.verify(
                receipt_bytes, root_public, verified_policy,
                expected_root_key_id="attacker-selected-root",
            )

    def test_current_anti_rollback_floor_is_rechecked(self):
        receipt_bytes, root_public, verified_policy = verified_context()
        with self.assertRaisesRegex(ValueError, "below the current external anti-rollback floor"):
            self.verify(
                receipt_bytes, root_public, verified_policy,
                minimum_policy_sequence=8,
            )

    def test_policy_expiry_is_rechecked_at_receipt_verification_time(self):
        receipt_bytes, root_public, verified_policy = verified_context()
        after_expiry = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
        with self.assertRaisesRegex(ValueError, "not currently valid"):
            self.verify(
                receipt_bytes, root_public, verified_policy,
                verification_time=after_expiry,
            )

    def test_policy_not_before_is_rechecked_at_receipt_verification_time(self):
        receipt_bytes, root_public, verified_policy = verified_context()
        before_validity = datetime(2026, 11, 24, 10, 30, tzinfo=timezone.utc)
        with self.assertRaisesRegex(ValueError, "not currently valid"):
            self.verify(
                receipt_bytes, root_public, verified_policy,
                verification_time=before_validity,
            )

    def test_receipt_claim_tampering_is_rejected_by_root_signature(self):
        receipt_bytes, root_public, verified_policy = verified_context()
        document = json.loads(receipt_bytes)
        document["artifacts"][0]["sha256"] = "a" * 64
        tampered = canonical(document)
        with self.assertRaisesRegex(ValueError, "signature verification failed"):
            self.verify(tampered, root_public, verified_policy)



    def test_raw_policy_entrypoint_rejects_invalid_receipt_before_policy_verification(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()
        cases = (
            ("non-bytes", bytearray(receipt_bytes), TypeError, "exact bytes"),
            ("empty", b"", ValueError, "must not be empty"),
            (
                "oversized",
                b"x" * (MAX_TRUST_RECEIPT_BYTES + 1),
                ValueError,
                "must not exceed",
            ),
        )
        for label, invalid_receipt, error_type, message in cases:
            with self.subTest(label=label):
                with patch(
                    "origen.independent_trust_adapter.verify_signed_trust_policy"
                ) as policy_verifier:
                    with self.assertRaisesRegex(error_type, message):
                        inspect_independent_provenance_with_signed_policy(
                            invalid_receipt,
                            signed_policy_envelope_bytes=policy_bytes,
                            pinned_root_public_key_bytes=root_public,
                            expected_root_key_id="offline-root-2026",
                            minimum_policy_sequence=7,
                            verification_time=NOW,
                        )
                    policy_verifier.assert_not_called()

    def test_noncanonical_signed_policy_bytes_are_rejected_at_deployment_entrypoint(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()
        noncanonical = b" " + policy_bytes + b"\n"
        with self.assertRaisesRegex(ValueError, "canonical JSON encoding"):
            inspect_independent_provenance_with_signed_policy(
                receipt_bytes,
                signed_policy_envelope_bytes=noncanonical,
                pinned_root_public_key_bytes=root_public,
                expected_root_key_id="offline-root-2026",
                minimum_policy_sequence=7,
                verification_time=NOW,
            )

    def test_raw_signed_policy_entrypoint_verifies_receipt_and_stays_blocked(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()
        result = inspect_independent_provenance_with_signed_policy(
            receipt_bytes,
            signed_policy_envelope_bytes=policy_bytes,
            pinned_root_public_key_bytes=root_public,
            expected_root_key_id="offline-root-2026",
            minimum_policy_sequence=7,
            verification_time=NOW,
        )
        self.assertIs(type(result.root_attestation), CryptographicallyVerifiedReceipt)
        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)
        self.assertEqual(result.blocking_reason, INDEPENDENT_TRUST_BACKEND_NOT_PROVISIONED)

    def test_raw_policy_envelope_tampering_is_rejected_before_receipt_inspection(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()
        document = json.loads(policy_bytes)
        document["policy_version"] = "policy-tampered"
        tampered = canonical(document)
        with self.assertRaisesRegex(ValueError, "trust-policy root signature verification failed"):
            inspect_independent_provenance_with_signed_policy(
                receipt_bytes,
                signed_policy_envelope_bytes=tampered,
                pinned_root_public_key_bytes=root_public,
                expected_root_key_id="offline-root-2026",
                minimum_policy_sequence=7,
                verification_time=NOW,
            )

    def test_raw_policy_entrypoint_rejects_wrong_root_pin(self):
        receipt_bytes, policy_bytes, _, _ = signed_policy_context()
        with self.assertRaisesRegex(ValueError, "trust-policy root signature verification failed"):
            inspect_independent_provenance_with_signed_policy(
                receipt_bytes,
                signed_policy_envelope_bytes=policy_bytes,
                pinned_root_public_key_bytes=b"x" * 32,
                expected_root_key_id="offline-root-2026",
                minimum_policy_sequence=7,
                verification_time=NOW,
            )

    def test_raw_policy_entrypoint_rejects_wrong_root_key_id(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()
        with self.assertRaisesRegex(ValueError, "does not match pinned deployment key"):
            inspect_independent_provenance_with_signed_policy(
                receipt_bytes,
                signed_policy_envelope_bytes=policy_bytes,
                pinned_root_public_key_bytes=root_public,
                expected_root_key_id="attacker-selected-root",
                minimum_policy_sequence=7,
                verification_time=NOW,
            )

    def test_raw_policy_entrypoint_rejects_rollback_floor(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()
        with self.assertRaisesRegex(ValueError, "below the externally pinned minimum"):
            inspect_independent_provenance_with_signed_policy(
                receipt_bytes,
                signed_policy_envelope_bytes=policy_bytes,
                pinned_root_public_key_bytes=root_public,
                expected_root_key_id="offline-root-2026",
                minimum_policy_sequence=8,
                verification_time=NOW,
            )

    def test_raw_policy_entrypoint_samples_original_timezone_exactly_once(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()

        class CountingUTC(tzinfo):
            def __init__(self):
                self.calls = 0

            def utcoffset(self, dt):
                self.calls += 1
                return timedelta(0)

            def dst(self, dt):
                return timedelta(0)

            def tzname(self, dt):
                return "UTC"

        clock = CountingUTC()
        instant = datetime(2026, 11, 24, 12, 0, tzinfo=clock)
        result = inspect_independent_provenance_with_signed_policy(
            receipt_bytes,
            signed_policy_envelope_bytes=policy_bytes,
            pinned_root_public_key_bytes=root_public,
            expected_root_key_id="offline-root-2026",
            minimum_policy_sequence=7,
            verification_time=instant,
        )
        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)
        self.assertEqual(clock.calls, 1)

    def test_raw_policy_entrypoint_has_no_verified_policy_object_parameter(self):
        parameters = inspect.signature(
            inspect_independent_provenance_with_signed_policy
        ).parameters
        self.assertNotIn("verified_policy", parameters)
        self.assertIn("signed_policy_envelope_bytes", parameters)


    def test_public_independent_gate_runs_after_receipt_verification_on_same_bytes_object(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()
        events = []
        original_verifier = verify_receipt_attestation_with_verified_policy

        def record_receipt_verification(raw, *args, **kwargs):
            events.append(("receipt", raw))
            return original_verifier(raw, *args, **kwargs)

        def record_independent_gate(raw):
            events.append(("gate", raw))
            return ProvenanceStatus.BLOCKED_PROVENANCE

        with patch(
            "origen.independent_trust_adapter.verify_receipt_attestation_with_verified_policy",
            side_effect=record_receipt_verification,
        ), patch(
            "origen.independent_trust_adapter.verify_independent_provenance",
            side_effect=record_independent_gate,
        ):
            result = inspect_independent_provenance_with_signed_policy(
                receipt_bytes,
                signed_policy_envelope_bytes=policy_bytes,
                pinned_root_public_key_bytes=root_public,
                expected_root_key_id="offline-root-2026",
                minimum_policy_sequence=7,
                verification_time=NOW,
            )

        self.assertEqual([event[0] for event in events], ["receipt", "gate"])
        self.assertIs(events[0][1], receipt_bytes)
        self.assertIs(events[1][1], receipt_bytes)
        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)

    def test_public_independent_gate_is_not_called_when_receipt_signature_fails(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()
        document = json.loads(receipt_bytes)
        document["commitments"]["candidate_sha256"] = "f" * 64
        tampered_receipt = canonical(document)

        with patch(
            "origen.independent_trust_adapter.verify_independent_provenance"
        ) as gate:
            with self.assertRaisesRegex(ValueError, "signature verification failed"):
                inspect_independent_provenance_with_signed_policy(
                    tampered_receipt,
                    signed_policy_envelope_bytes=policy_bytes,
                    pinned_root_public_key_bytes=root_public,
                    expected_root_key_id="offline-root-2026",
                    minimum_policy_sequence=7,
                    verification_time=NOW,
                )
            gate.assert_not_called()

    def test_public_independent_gate_rejects_unexpected_status(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()
        with patch(
            "origen.independent_trust_adapter.verify_independent_provenance",
            return_value="BLOCKED_PROVENANCE",
        ):
            with self.assertRaisesRegex(
                RuntimeError,
                "independent provenance adapter violated its fail-closed contract",
            ):
                inspect_independent_provenance_with_signed_policy(
                    receipt_bytes,
                    signed_policy_envelope_bytes=policy_bytes,
                    pinned_root_public_key_bytes=root_public,
                    expected_root_key_id="offline-root-2026",
                    minimum_policy_sequence=7,
                    verification_time=NOW,
                )

    def test_public_independent_gate_backend_error_is_not_suppressed(self):
        receipt_bytes, policy_bytes, root_public, _ = signed_policy_context()
        with patch(
            "origen.independent_trust_adapter.verify_independent_provenance",
            side_effect=RuntimeError("synthetic backend unavailable"),
        ):
            with self.assertRaisesRegex(RuntimeError, "synthetic backend unavailable"):
                inspect_independent_provenance_with_signed_policy(
                    receipt_bytes,
                    signed_policy_envelope_bytes=policy_bytes,
                    pinned_root_public_key_bytes=root_public,
                    expected_root_key_id="offline-root-2026",
                    minimum_policy_sequence=7,
                    verification_time=NOW,
                )


if __name__ == "__main__":
    unittest.main()
