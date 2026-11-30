from __future__ import annotations

import base64
import hashlib
import json
import unittest
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace
from unittest.mock import patch

from origen.classic_receipt_nested_timestamp_v2 import (
    canonical_classic_receipt_nested_timestamp_payload_v2,
    verify_classic_receipt_nested_timestamp_v2,
)
from origen.independent_trust_adapter import ProvenanceStatus
from origen.physical_evidence_verifier_v2 import CLASSIC_PHYSICAL_POLICY_DOMAIN
from origen.receipt_policy_integration_v3 import (
    RECEIPT_ATTESTATION_ARTIFACT_TYPE,
    RECEIPT_ATTESTER_ROLE,
)
from origen.trust_verifier_v1 import (
    TrustPolicy,
    TrustedIssuerKey,
    _build_verified_receipt,
)
from origen.rfc3161_tsa_verifier_v1 import RFC3161Inspection


NOW = datetime(2026, 11, 28, 22, 0, tzinfo=timezone.utc)
CLOSE = "2026-11-29T03:00:00Z"
OID = "1.2.3.4"
RECEIPT_BYTES = b"synthetic-canonical-receipt"
MANIFEST_BYTES = b"synthetic-canonical-manifest"
POLICY_BYTES = b"synthetic-canonical-v3-policy"
NESTED_BUNDLE = b"synthetic-v1-nested-bundle"
NESTED_TOKEN = b"synthetic-v1-timestamp-token"
RECEIPT_TOKEN = b"synthetic-v2-receipt-timestamp-token"
ARTIFACT = b"synthetic-draw-acta"
ARTIFACT_SHA = hashlib.sha256(ARTIFACT).hexdigest()
MANIFEST_SHA = hashlib.sha256(MANIFEST_BYTES).hexdigest()
POLICY_SHA = hashlib.sha256(POLICY_BYTES).hexdigest()


def _timestamp_inspection(
    token: bytes,
    message: bytes,
    *,
    serial_number: int,
    gen_time_utc: datetime,
    accuracy_microseconds: int = 100_000,
) -> RFC3161Inspection:
    """Return the exact immutable result type produced by the RFC3161 verifier."""
    return RFC3161Inspection(
        token_sha256=hashlib.sha256(token).hexdigest(),
        message_imprint_algorithm="sha256",
        message_imprint_hex=hashlib.sha256(message).hexdigest(),
        gen_time_utc=gen_time_utc,
        serial_number=serial_number,
        policy_oid=OID,
        accuracy_microseconds=accuracy_microseconds,
        ordering=False,
        tsa_certificate_sha256="d" * 64,
        tsa_identity_sha256s=("c" * 64,),
        tsa_root_certificate_sha256="b" * 64,
        certificate_chain_length=2,
        nonce_verified=True,
        trust_anchor_source="CALLER_SUPPLIED_UNAUTHENTICATED",
        verification_clock_source="CALLER_SUPPLIED_UNAUTHENTICATED",
        revocation_status="NOT_CHECKED",
        provenance_status="BLOCKED_PROVENANCE",
    )


def make_case():
    target = SimpleNamespace(
        modality="CLASSIC",
        contest_id="12402",
        draw_close_at_utc=CLOSE,
    )
    manifest = SimpleNamespace(
        target=target,
        artifacts=(
            SimpleNamespace(
                artifact_type="DRAW-ACTA",
                sha256=ARTIFACT_SHA,
                byte_length=len(ARTIFACT),
                contest_id="12402",
            ),
        ),
        signatures=(),
    )
    receipt = SimpleNamespace(
        raw_sha256=hashlib.sha256(RECEIPT_BYTES).hexdigest(),
        target=SimpleNamespace(
            modality="CLASSIC",
            contest_id="12402",
            draw_close_at_utc=CLOSE,
        ),
        artifacts=(
            SimpleNamespace(
                artifact_type="PHYSICAL-EVIDENCE-MANIFEST",
                sha256=MANIFEST_SHA,
                byte_length=len(MANIFEST_BYTES),
                contest_id="12402",
            ),
            SimpleNamespace(
                artifact_type="DRAW-ACTA",
                sha256=ARTIFACT_SHA,
                byte_length=len(ARTIFACT),
                contest_id="12402",
            ),
        ),
        attestation=SimpleNamespace(signed_at_utc="2026-11-28T20:55:00Z"),
    )
    policy = SimpleNamespace(
        policy=TrustPolicy(
            policy_version="v1",
            issuer_keys=(
                TrustedIssuerKey(
                    issuer_id="synthetic-receipt-issuer",
                    key_id="synthetic-receipt-key",
                    public_key_bytes=b"i" * 32,
                    valid_from_utc=datetime(2026, 1, 1, tzinfo=timezone.utc),
                    valid_until_utc=datetime(2027, 1, 1, tzinfo=timezone.utc),
                    revoked=False,
                ),
            ),
        ),
        policy_domain=CLASSIC_PHYSICAL_POLICY_DOMAIN,
        policy_sequence=7,
        root_key_id="synthetic-root",
        envelope_sha256=POLICY_SHA,
        issued_at_utc=datetime(2026, 11, 28, 20, 0, tzinfo=timezone.utc),
        not_before_utc=datetime(2026, 11, 28, 20, 0, tzinfo=timezone.utc),
        expires_at_utc=datetime(2026, 11, 30, 0, 0, tzinfo=timezone.utc),
        key_authorizations=((
            "synthetic-receipt-issuer",
            "synthetic-receipt-key",
            RECEIPT_ATTESTER_ROLE,
            (RECEIPT_ATTESTATION_ARTIFACT_TYPE,),
        ),),
    )
    verified_receipt = _build_verified_receipt(
        receipt,
        "synthetic-receipt-issuer",
        "synthetic-receipt-key",
        NOW,
        "a" * 64,
    )
    nested = SimpleNamespace(
        timestamp=_timestamp_inspection(
            NESTED_TOKEN,
            NESTED_BUNDLE,
            serial_number=101,
            gen_time_utc=datetime(
                2026, 11, 29, 2, 59, 54, 900_000, tzinfo=timezone.utc
            ),
        ),
        provenance_status=ProvenanceStatus.BLOCKED_PROVENANCE,
        bundle_sha256=hashlib.sha256(NESTED_BUNDLE).hexdigest(),
        timestamp_token_sha256=hashlib.sha256(NESTED_TOKEN).hexdigest(),
        manifest_sha256=MANIFEST_SHA,
        policy_envelope_sha256=POLICY_SHA,
        accuracy_upper_bound_utc=datetime(2026, 11, 29, 2, 59, 55, tzinfo=timezone.utc),
        classic_draw_close_at_utc=datetime(2026, 11, 29, 3, 0, tzinfo=timezone.utc),
        remaining_blockers=("SYNTHETIC_NESTED_TSA_ONLY",),
    )
    return receipt, manifest, policy, verified_receipt, nested


class StatefulTimezone(tzinfo):
    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return timedelta(0)

    def dst(self, dt):
        return timedelta(0)


class ClassicReceiptNestedTimestampV2Tests(unittest.TestCase):
    def invoke(self, **overrides):
        receipt, manifest, policy, verified_receipt, nested = make_case()
        args = {
            "original_receipt_bytes": RECEIPT_BYTES,
            "original_manifest_bytes": MANIFEST_BYTES,
            "signed_policy_envelope_bytes": POLICY_BYTES,
            "artifact_bytes_by_sha256": {ARTIFACT_SHA: ARTIFACT},
            "signature_bytes_by_sha256": {},
            "nested_timestamp_token_der": NESTED_TOKEN,
            "receipt_timestamp_token_der": RECEIPT_TOKEN,
            "pinned_root_public_key_bytes": b"r" * 32,
            "expected_root_key_id": "synthetic-root",
            "minimum_policy_sequence": 7,
            "pinned_tsa_root_certificate_der": b"synthetic-tsa-root",
            "expected_tsa_root_sha256": "b" * 64,
            "expected_tsa_policy_oid": OID,
            "expected_nested_nonce": 101,
            "expected_receipt_nonce": 202,
            "verification_time": NOW,
        }
        args.update(overrides)

        def timestamp_side_effect(token, message, **kwargs):
            self.assertIs(kwargs["verification_time"].tzinfo, timezone.utc)
            return _timestamp_inspection(
                token,
                message,
                serial_number=202,
                gen_time_utc=datetime(
                    2026, 11, 29, 2, 59, 58, tzinfo=timezone.utc
                ),
            )

        with (
            patch(
                "origen.classic_receipt_nested_timestamp_v2.parse_unverified_receipt",
                return_value=receipt,
            ) as parse_receipt,
            patch(
                "origen.classic_receipt_nested_timestamp_v2.parse_unverified_physical_manifest",
                return_value=manifest,
            ) as parse_manifest,
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_signed_trust_policy_v3",
                return_value=policy,
            ) as verify_policy,
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_receipt_attestation",
                return_value=verified_receipt,
            ) as verify_receipt,
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_receipt_role_authorization_v3",
                create=True,
            ) as verify_role_authorization,
            patch(
                "origen.classic_receipt_nested_timestamp_v2.canonical_nested_signature_bundle_timestamp_payload_v1",
                return_value=NESTED_BUNDLE,
            ) as build_nested_bundle,
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_nested_signature_bundle_timestamp_v1",
                return_value=nested,
            ) as verify_nested,
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_rfc3161_timestamp_token",
                side_effect=timestamp_side_effect,
            ) as verify_receipt_timestamp,
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_independent_provenance",
                return_value=ProvenanceStatus.BLOCKED_PROVENANCE,
            ) as gate,
        ):
            result = verify_classic_receipt_nested_timestamp_v2(**args)
        return result, (
            parse_receipt,
            parse_manifest,
            verify_policy,
            verify_receipt,
            verify_role_authorization,
            build_nested_bundle,
            verify_nested,
            verify_receipt_timestamp,
            gate,
        )

    def test_v2_payload_contains_exact_receipt_bundle_and_first_token_bytes(self):
        payload = canonical_classic_receipt_nested_timestamp_payload_v2(
            RECEIPT_BYTES,
            NESTED_BUNDLE,
            NESTED_TOKEN,
            manifest_sha256=MANIFEST_SHA,
            policy_envelope_sha256=POLICY_SHA,
        )
        document = json.loads(payload)
        self.assertEqual(document["schema_version"], "origen.classic-receipt-nested-timestamp.v2")
        self.assertEqual(base64.b64decode(document["receipt_bytes_b64"]), RECEIPT_BYTES)
        self.assertEqual(base64.b64decode(document["nested_bundle_bytes_b64"]), NESTED_BUNDLE)
        self.assertEqual(
            base64.b64decode(document["nested_timestamp_token_der_b64"]),
            NESTED_TOKEN,
        )
        self.assertEqual(document["receipt_sha256"], hashlib.sha256(RECEIPT_BYTES).hexdigest())
        self.assertEqual(document["nested_bundle_sha256"], hashlib.sha256(NESTED_BUNDLE).hexdigest())

    def test_receipt_mutation_changes_the_exact_timestamp_imprint(self):
        first = canonical_classic_receipt_nested_timestamp_payload_v2(
            RECEIPT_BYTES,
            NESTED_BUNDLE,
            NESTED_TOKEN,
            manifest_sha256=MANIFEST_SHA,
            policy_envelope_sha256=POLICY_SHA,
        )
        second = canonical_classic_receipt_nested_timestamp_payload_v2(
            RECEIPT_BYTES + b"-mutated",
            NESTED_BUNDLE,
            NESTED_TOKEN,
            manifest_sha256=MANIFEST_SHA,
            policy_envelope_sha256=POLICY_SHA,
        )
        self.assertNotEqual(first, second)
        self.assertNotEqual(hashlib.sha256(first).digest(), hashlib.sha256(second).digest())

    def test_happy_path_timestamps_receipt_and_nested_bundle_before_final_blocked_gate(self):
        result, mocks = self.invoke()
        (
            parse_receipt,
            parse_manifest,
            verify_policy,
            verify_receipt,
            verify_role_authorization,
            build_nested_bundle,
            verify_nested,
            verify_receipt_timestamp,
            gate,
        ) = mocks
        self.assertEqual(
            [mock.call_count for mock in mocks],
            [1, 1, 1, 1, 1, 1, 1, 1, 1],
        )
        verify_role_authorization.assert_called_once_with(
            verify_policy.return_value,
            verify_receipt.return_value,
        )
        verify_receipt.assert_called_once_with(
            RECEIPT_BYTES,
            verify_policy.return_value.policy,
            verification_time=NOW,
        )
        verify_nested.assert_called_once()
        self.assertEqual(
            verify_nested.call_args.kwargs["expected_nonce"],
            101,
        )
        self.assertEqual(
            verify_receipt_timestamp.call_args.kwargs["expected_nonce"],
            202,
        )
        gate.assert_called_once_with(RECEIPT_BYTES)
        self.assertIs(gate.call_args.args[0], RECEIPT_BYTES)
        self.assertTrue(result.receipt_existence_preclose_verified)
        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)
        self.assertEqual(
            result.status,
            "RECEIPT_AND_NESTED_EVIDENCE_TIMESTAMPED_NOT_AUTHENTICATED",
        )
        self.assertIn(
            "RECEIPT_INCLUSIVE_TIMESTAMP_BUNDLE_NOT_YET_COMMITTED_IN_LEDGER_V3",
            result.remaining_blockers,
        )
        stamped_payload = verify_receipt_timestamp.call_args.args[1]
        stamped_document = json.loads(stamped_payload)
        self.assertEqual(
            base64.b64decode(stamped_document["receipt_bytes_b64"]),
            RECEIPT_BYTES,
        )
        self.assertEqual(
            base64.b64decode(stamped_document["nested_bundle_bytes_b64"]),
            NESTED_BUNDLE,
        )
        self.assertEqual(
            base64.b64decode(stamped_document["nested_timestamp_token_der_b64"]),
            NESTED_TOKEN,
        )

    def test_v2_composition_requires_signed_receipt_role_authorization(self):
        # Regression: V2 must not stop at Ed25519 signature validity. It must
        # invoke the V3 signed issuer/key/role/artifact authorization bridge.
        _, mocks = self.invoke()
        mocks[4].assert_called_once_with(
            mocks[2].return_value,
            mocks[3].return_value,
        )

    def test_receipt_signature_failure_prevents_both_timestamp_steps_and_public_gate(self):
        receipt, manifest, policy, _, _ = make_case()
        with (
            patch(
                "origen.classic_receipt_nested_timestamp_v2.parse_unverified_receipt",
                return_value=receipt,
            ),
            patch(
                "origen.classic_receipt_nested_timestamp_v2.parse_unverified_physical_manifest",
                return_value=manifest,
            ),
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_signed_trust_policy_v3",
                return_value=policy,
            ),
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_receipt_attestation",
                side_effect=ValueError("bad receipt signature"),
            ),
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_nested_signature_bundle_timestamp_v1",
            ) as nested,
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_rfc3161_timestamp_token",
            ) as receipt_timestamp,
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_independent_provenance",
            ) as gate,
        ):
            with self.assertRaisesRegex(ValueError, "bad receipt signature"):
                verify_classic_receipt_nested_timestamp_v2(
                    RECEIPT_BYTES,
                    MANIFEST_BYTES,
                    POLICY_BYTES,
                    {ARTIFACT_SHA: ARTIFACT},
                    {},
                    NESTED_TOKEN,
                    RECEIPT_TOKEN,
                    pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root",
                    minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64,
                    expected_tsa_policy_oid=OID,
                    expected_nested_nonce=101,
                    expected_receipt_nonce=202,
                    verification_time=NOW,
                )
        nested.assert_not_called()
        receipt_timestamp.assert_not_called()
        gate.assert_not_called()

    def test_identical_nonces_are_rejected_before_any_crypto(self):
        with patch(
            "origen.classic_receipt_nested_timestamp_v2.verify_signed_trust_policy_v3"
        ) as verify_policy:
            with self.assertRaisesRegex(ValueError, "must be distinct"):
                self.invoke(expected_receipt_nonce=101)
        verify_policy.assert_not_called()

    def test_receipt_timestamp_interval_must_follow_nested_timestamp_interval(self):
        receipt, manifest, policy, verified_receipt, nested = make_case()

        def early_timestamp(token, message, **kwargs):
            return _timestamp_inspection(
                token,
                message,
                serial_number=202,
                gen_time_utc=datetime(
                    2026, 11, 29, 2, 59, 55, tzinfo=timezone.utc
                ),
            )

        with (
            patch("origen.classic_receipt_nested_timestamp_v2.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_v2.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_receipt_attestation", return_value=verified_receipt),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_receipt_role_authorization_v3"),
            patch("origen.classic_receipt_nested_timestamp_v2.canonical_nested_signature_bundle_timestamp_payload_v1", return_value=NESTED_BUNDLE),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_nested_signature_bundle_timestamp_v1", return_value=nested),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_rfc3161_timestamp_token", side_effect=early_timestamp),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_independent_provenance") as gate,
        ):
            with self.assertRaisesRegex(ValueError, "strictly later"):
                verify_classic_receipt_nested_timestamp_v2(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES,
                    {ARTIFACT_SHA: ARTIFACT}, {}, NESTED_TOKEN, RECEIPT_TOKEN,
                    pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid=OID,
                    expected_nested_nonce=101, expected_receipt_nonce=202,
                    verification_time=NOW,
                )
        gate.assert_not_called()

    def test_receipt_timestamp_must_be_strictly_preclose(self):
        receipt, manifest, policy, verified_receipt, nested = make_case()

        def after_close(token, message, **kwargs):
            return _timestamp_inspection(
                token,
                message,
                serial_number=202,
                gen_time_utc=datetime(2026, 11, 29, 3, 0, tzinfo=timezone.utc),
                accuracy_microseconds=0,
            )

        with (
            patch("origen.classic_receipt_nested_timestamp_v2.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_v2.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_receipt_attestation", return_value=verified_receipt),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_receipt_role_authorization_v3"),
            patch("origen.classic_receipt_nested_timestamp_v2.canonical_nested_signature_bundle_timestamp_payload_v1", return_value=NESTED_BUNDLE),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_nested_signature_bundle_timestamp_v1", return_value=nested),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_rfc3161_timestamp_token", side_effect=after_close),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_independent_provenance") as gate,
        ):
            with self.assertRaisesRegex(ValueError, "strictly before Classic close"):
                verify_classic_receipt_nested_timestamp_v2(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES,
                    {ARTIFACT_SHA: ARTIFACT}, {}, NESTED_TOKEN, RECEIPT_TOKEN,
                    pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid=OID,
                    expected_nested_nonce=101, expected_receipt_nonce=202,
                    verification_time=NOW,
                )
        gate.assert_not_called()

    def test_de_las_tres_1500_manifest_is_rejected(self):
        receipt, manifest, policy, verified_receipt, nested = make_case()
        receipt.target.draw_close_at_utc = "2026-11-28T21:00:00Z"
        manifest.target.draw_close_at_utc = "2026-11-28T21:00:00Z"
        receipt.target.draw_close_at_utc = manifest.target.draw_close_at_utc
        with (
            patch("origen.classic_receipt_nested_timestamp_v2.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_v2.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_receipt_attestation", return_value=verified_receipt),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_receipt_role_authorization_v3"),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_nested_signature_bundle_timestamp_v1") as nested_verify,
            patch("origen.classic_receipt_nested_timestamp_v2.verify_independent_provenance") as gate,
        ):
            with self.assertRaisesRegex(ValueError, "exactly 21:00"):
                verify_classic_receipt_nested_timestamp_v2(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES,
                    {ARTIFACT_SHA: ARTIFACT}, {}, NESTED_TOKEN, RECEIPT_TOKEN,
                    pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid=OID,
                    expected_nested_nonce=101, expected_receipt_nonce=202,
                    verification_time=NOW,
                )
        nested_verify.assert_not_called()
        gate.assert_not_called()

    def test_unexpected_public_gate_status_is_rejected(self):
        receipt, manifest, policy, verified_receipt, nested = make_case()
        with (
            patch("origen.classic_receipt_nested_timestamp_v2.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_v2.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_receipt_attestation", return_value=verified_receipt),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_receipt_role_authorization_v3"),
            patch("origen.classic_receipt_nested_timestamp_v2.canonical_nested_signature_bundle_timestamp_payload_v1", return_value=NESTED_BUNDLE),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_nested_signature_bundle_timestamp_v1", return_value=nested),
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_rfc3161_timestamp_token",
                side_effect=lambda token, message, **kwargs: _timestamp_inspection(
                    token,
                    message,
                    serial_number=202,
                    gen_time_utc=datetime(
                        2026, 11, 29, 2, 59, 58, tzinfo=timezone.utc
                    ),
                ),
            ),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_independent_provenance", return_value="BLOCKED_PROVENANCE"),
        ):
            with self.assertRaisesRegex(RuntimeError, "unexpected status"):
                verify_classic_receipt_nested_timestamp_v2(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES,
                    {ARTIFACT_SHA: ARTIFACT}, {}, NESTED_TOKEN, RECEIPT_TOKEN,
                    pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid=OID,
                    expected_nested_nonce=101, expected_receipt_nonce=202,
                    verification_time=NOW,
                )

    def test_signed_at_claim_cannot_postdate_the_receipt_timestamp_upper_bound(self):
        receipt, manifest, policy, verified_receipt, nested = make_case()
        receipt.attestation.signed_at_utc = "2026-11-29T02:59:58.200Z"

        def receipt_timestamp_after_claim(token, message, **kwargs):
            return _timestamp_inspection(
                token,
                message,
                serial_number=202,
                gen_time_utc=datetime(
                    2026, 11, 29, 2, 59, 58, tzinfo=timezone.utc
                ),
            )

        with (
            patch("origen.classic_receipt_nested_timestamp_v2.parse_unverified_receipt", return_value=receipt),
            patch("origen.classic_receipt_nested_timestamp_v2.parse_unverified_physical_manifest", return_value=manifest),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_signed_trust_policy_v3", return_value=policy),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_receipt_attestation", return_value=verified_receipt),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_receipt_role_authorization_v3"),
            patch("origen.classic_receipt_nested_timestamp_v2.canonical_nested_signature_bundle_timestamp_payload_v1", return_value=NESTED_BUNDLE),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_nested_signature_bundle_timestamp_v1", return_value=nested),
            patch("origen.classic_receipt_nested_timestamp_v2.verify_rfc3161_timestamp_token", side_effect=receipt_timestamp_after_claim),
            patch(
                "origen.classic_receipt_nested_timestamp_v2.verify_independent_provenance",
                return_value=ProvenanceStatus.BLOCKED_PROVENANCE,
            ) as gate,
        ):
            with self.assertRaisesRegex(ValueError, "signed_at_utc claim is later than receipt timestamp upper bound"):
                verify_classic_receipt_nested_timestamp_v2(
                    RECEIPT_BYTES, MANIFEST_BYTES, POLICY_BYTES,
                    {ARTIFACT_SHA: ARTIFACT}, {}, NESTED_TOKEN, RECEIPT_TOKEN,
                    pinned_root_public_key_bytes=b"r" * 32,
                    expected_root_key_id="synthetic-root", minimum_policy_sequence=7,
                    pinned_tsa_root_certificate_der=b"synthetic-tsa-root",
                    expected_tsa_root_sha256="b" * 64, expected_tsa_policy_oid=OID,
                    expected_nested_nonce=101, expected_receipt_nonce=202,
                    verification_time=datetime(2026, 11, 29, 3, 5, tzinfo=timezone.utc),
                )
        gate.assert_not_called()

    def test_stateful_caller_timezone_is_sampled_once(self):
        tz = StatefulTimezone()
        caller_time = datetime(2026, 11, 28, 22, 0, tzinfo=tz)
        result, mocks = self.invoke(verification_time=caller_time)
        self.assertEqual(tz.calls, 1)
        verify_policy = mocks[2]
        verify_receipt = mocks[3]
        verify_nested = mocks[6]
        verify_second = mocks[7]
        for mock in (verify_policy, verify_receipt, verify_nested, verify_second):
            self.assertIs(mock.call_args.kwargs["verification_time"].tzinfo, timezone.utc)
        self.assertTrue(result.receipt_existence_preclose_verified)


if __name__ == "__main__":
    unittest.main()
