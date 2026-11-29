"""End-to-end F-21 regressions with real Ed25519 policy and receipt bytes."""
from __future__ import annotations

import hashlib
import json
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from origen.classic_receipt_nested_timestamp_v2 import (
    verify_classic_receipt_nested_timestamp_v2,
)
from origen.physical_evidence_verifier_v2 import CLASSIC_PHYSICAL_POLICY_DOMAIN
from origen.receipt_policy_integration_v3 import (
    RECEIPT_ATTESTATION_ARTIFACT_TYPE,
    RECEIPT_ATTESTER_ROLE,
)
from test_physical_evidence_verifier_v2 import fixture as physical_fixture
from test_receipt_policy_integration_v3 import (
    ROOT_KEY_ID,
    signed_v3_policy,
)
from test_trust_receipt_v1 import valid_document as valid_receipt_document
from test_trust_verifier_v1 import sign_document


VERIFICATION_TIME = datetime(2026, 11, 28, 22, 0, tzinfo=timezone.utc)
RECEIPT_SIGNED_AT = "2026-11-23T02:55:00Z"


def real_signed_case():
    physical = physical_fixture()
    manifest_document = physical["document"]
    raw_manifest = physical["raw_manifest_bytes"]
    contest_id = manifest_document["target"]["contest_id"]
    close_at = manifest_document["target"]["draw_close_at_utc"]

    receipt_document = valid_receipt_document(close_at=close_at)
    receipt_document["target"]["contest_id"] = contest_id
    target_list_bytes = json.dumps(
        [contest_id], separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")
    receipt_document["target"]["target_list_sha256"] = hashlib.sha256(
        target_list_bytes
    ).hexdigest()
    receipt_document["receipt_attestation"]["signed_at_utc"] = RECEIPT_SIGNED_AT
    receipt_document["trusted_time_proofs"][0]["event_at_utc"] = RECEIPT_SIGNED_AT
    for seal in receipt_document["output_seals"]:
        seal["target_contest_id"] = contest_id

    receipt_document["artifacts"] = [
        {
            "artifact_type": "PHYSICAL-EVIDENCE-MANIFEST",
            "sha256": hashlib.sha256(raw_manifest).hexdigest(),
            "byte_length": len(raw_manifest),
            "contest_id": contest_id,
        },
        *[
            {
                "artifact_type": artifact["artifact_type"],
                "sha256": artifact["sha256"],
                "byte_length": artifact["byte_length"],
                "contest_id": artifact["contest_id"],
            }
            for artifact in manifest_document["artifacts"]
        ],
    ]
    receipt_document["artifacts"].sort(key=lambda item: item["artifact_type"])

    receipt_private_key = Ed25519PrivateKey.generate()
    receipt_public_key_bytes = receipt_private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    raw_receipt = sign_document(receipt_document, receipt_private_key)
    return physical, raw_receipt, receipt_public_key_bytes


class ClassicReceiptNestedTimestampV2RealSignatureTests(unittest.TestCase):
    def test_v2_rejects_real_ed25519_receipt_without_exact_role_artifact_or_effectivity(self):
        physical, raw_receipt, receipt_public_key_bytes = real_signed_case()
        common = {
            "original_receipt_bytes": raw_receipt,
            "original_manifest_bytes": physical["raw_manifest_bytes"],
            "artifact_bytes_by_sha256": physical["artifact_bytes_by_sha256"],
            "signature_bytes_by_sha256": physical["signature_bytes_by_sha256"],
            "nested_timestamp_token_der": b"unused-nested-token",
            "receipt_timestamp_token_der": b"unused-receipt-token",
            "expected_root_key_id": ROOT_KEY_ID,
            "minimum_policy_sequence": 17,
            "pinned_tsa_root_certificate_der": b"not-used-before-role-rejection",
            "expected_tsa_root_sha256": "b" * 64,
            "expected_tsa_policy_oid": "1.2.3.4",
            "expected_nested_nonce": 101,
            "expected_receipt_nonce": 202,
            "verification_time": VERIFICATION_TIME,
        }
        cases = (
            (
                "wrong-role",
                {
                    "role": "UNRELATED-RECEIPT-ROLE",
                    "artifact_types": (RECEIPT_ATTESTATION_ARTIFACT_TYPE,),
                },
                "receipt root issuer/key is not authorized by the signed V3 policy",
            ),
            (
                "wrong-artifact",
                {
                    "role": RECEIPT_ATTESTER_ROLE,
                    "artifact_types": ("DRAW-ACTA",),
                },
                "receipt root issuer/key is not authorized by the signed V3 policy",
            ),
            (
                "policy-not-effective-at-signed-at",
                {
                    "role": RECEIPT_ATTESTER_ROLE,
                    "artifact_types": (RECEIPT_ATTESTATION_ARTIFACT_TYPE,),
                    "issued_at_utc": "2026-11-23T02:56:00Z",
                    "not_before_utc": "2026-11-23T02:56:00Z",
                },
                "receipt root attestation signing time is outside the signed V3 policy validity interval",
            ),
        )

        for label, policy_options, expected_error in cases:
            with self.subTest(case=label):
                policy_bytes, root_public_key_bytes = signed_v3_policy(
                    receipt_public_key_bytes,
                    **policy_options,
                )
                with (
                    patch(
                        "origen.classic_receipt_nested_timestamp_v2.verify_nested_signature_bundle_timestamp_v1"
                    ) as nested_timestamp,
                    patch(
                        "origen.classic_receipt_nested_timestamp_v2.verify_rfc3161_timestamp_token"
                    ) as receipt_timestamp,
                    patch(
                        "origen.classic_receipt_nested_timestamp_v2.verify_independent_provenance"
                    ) as public_gate,
                ):
                    with self.assertRaisesRegex(ValueError, expected_error):
                        verify_classic_receipt_nested_timestamp_v2(
                            signed_policy_envelope_bytes=policy_bytes,
                            pinned_root_public_key_bytes=root_public_key_bytes,
                            **common,
                        )
                    nested_timestamp.assert_not_called()
                    receipt_timestamp.assert_not_called()
                    public_gate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
