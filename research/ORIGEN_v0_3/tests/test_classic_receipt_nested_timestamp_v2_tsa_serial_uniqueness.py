"""Real-CMS regression for RFC3161 serial uniqueness across the V2 pair."""

from __future__ import annotations

import base64
import hashlib
import json
import unittest
from datetime import datetime, timezone

from asn1crypto import cms, tsp, x509 as asn1_x509
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, ed25519

from origen.classic_receipt_nested_timestamp_v2 import (
    canonical_classic_receipt_nested_timestamp_payload_v2,
    verify_classic_receipt_nested_timestamp_v2,
)
from origen.nested_signature_bundle_timestamp_v1 import (
    canonical_nested_signature_bundle_timestamp_payload_v1,
)
from origen.physical_evidence_verifier_v3 import (
    canonical_physical_manifest_signature_payload_v2,
)
from origen.rfc3161_tsa_verifier_v1 import verify_rfc3161_timestamp_token
from test_classic_receipt_nested_timestamp_v2_real_signatures import (
    VERIFICATION_TIME,
    real_signed_case,
)
from test_physical_evidence_manifest_v1 import encode
from test_receipt_policy_integration_v3 import (
    POLICY_SEQUENCE,
    ROOT_KEY_ID,
    signed_v3_policy,
)
from test_rfc3161_tsa_verifier_v1 import _certs
from test_trust_verifier_v1 import sign_document
from unittest.mock import patch

from origen.independent_trust_adapter import ProvenanceStatus

TSA_POLICY_OID = "1.2.3.4.5"
NESTED_NONCE = 71001
RECEIPT_NONCE = 71002
DUPLICATE_TSA_SERIAL = 777
NESTED_GEN_TIME = datetime(2026, 11, 23, 2, 55, tzinfo=timezone.utc)
RECEIPT_GEN_TIME = datetime(2026, 11, 23, 2, 56, tzinfo=timezone.utc)


def _resign_physical_manifest_v3(physical):
    """Re-sign the synthetic physical claims with the production V3 payload."""
    payload = canonical_physical_manifest_signature_payload_v2(
        physical["raw_manifest_bytes"]
    )
    signatures = {}
    for claim in physical["document"]["signatures"]:
        identity = (claim["subject_id"], claim["key_id"])
        signature = physical["private_by_identity"][identity].sign(payload)
        digest = hashlib.sha256(signature).hexdigest()
        claim["signature_sha256"] = digest
        signatures[digest] = signature
    physical["raw_manifest_bytes"] = encode(physical["document"])
    physical["signature_bytes_by_sha256"] = signatures
    if canonical_physical_manifest_signature_payload_v2(
        physical["raw_manifest_bytes"]
    ) != payload:
        raise AssertionError("V3 physical signature payload changed after digest installation")


def _receipt_for_updated_manifest(raw_receipt, raw_manifest):
    document = json.loads(raw_receipt.decode("utf-8"))
    manifest_claim = next(
        item for item in document["artifacts"]
        if item["artifact_type"] == "PHYSICAL-EVIDENCE-MANIFEST"
    )
    manifest_claim["sha256"] = hashlib.sha256(raw_manifest).hexdigest()
    manifest_claim["byte_length"] = len(raw_manifest)
    private_key = ed25519.Ed25519PrivateKey.generate()
    public_key_bytes = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return sign_document(document, private_key), public_key_bytes


def _policy_with_receipt_and_physical_signers(
    physical,
    receipt_public_key_bytes,
    *,
    receipt_key_valid_until_utc="2027-01-01T00:00:00Z",
):
    artifact_types = {
        item["sha256"]: item["artifact_type"]
        for item in physical["document"]["artifacts"]
    }
    roles_by_identity = {}
    for claim in physical["document"]["signatures"]:
        identity = (claim["subject_id"], claim["key_id"])
        roles_by_identity.setdefault(identity, {}).setdefault(
            claim["role"], set()
        ).add(artifact_types[claim["artifact_sha256"]])

    additional_keys = []
    for identity, private_key in sorted(
        physical["private_by_identity"].items()
    ):
        subject_id, key_id = identity
        public_key_bytes = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        authorizations = [
            {
                "role": role,
                "artifact_types": sorted(types),
            }
            for role, types in sorted(roles_by_identity[identity].items())
        ]
        additional_keys.append({
            "issuer_id": subject_id,
            "key_id": key_id,
            "public_key_b64": base64.b64encode(public_key_bytes).decode("ascii"),
            "valid_from_utc": "2026-01-01T00:00:00Z",
            "valid_until_utc": "2027-01-01T00:00:00Z",
            "revoked": False,
            "authorizations": authorizations,
        })
    return signed_v3_policy(
        receipt_public_key_bytes,
        issuer_key_valid_until_utc=receipt_key_valid_until_utc,
        additional_issuer_keys=additional_keys,
    )


def _signed_token_with_shared_tsa(
    data: bytes,
    *,
    root: x509.Certificate,
    tsa: x509.Certificate,
    tsa_key,
    gen_time: datetime,
    nonce: int,
    serial_number: int,
) -> bytes:
    """Issue a real CMS/RFC3161 token using the same TSA identity and key."""
    tst_info = tsp.TSTInfo({
        "version": "v1",
        "policy": TSA_POLICY_OID,
        "message_imprint": {
            "hash_algorithm": {"algorithm": "sha256"},
            "hashed_message": hashlib.sha256(data).digest(),
        },
        "serial_number": serial_number,
        "gen_time": gen_time,
        "nonce": nonce,
        "accuracy": {"millis": 100},
        "tsa": asn1_x509.GeneralName(
            name="directory_name",
            value=asn1_x509.Name.load(
                tsa.subject.public_bytes(),
                strict=True,
            ),
        ),
    })
    tst_bytes = tst_info.dump()
    cert_der = tsa.public_bytes(serialization.Encoding.DER)
    cert_asn1 = asn1_x509.Certificate.load(cert_der)
    attrs = cms.CMSAttributes([
        cms.CMSAttribute({"type": "content_type", "values": ["tst_info"]}),
        cms.CMSAttribute({
            "type": "message_digest",
            "values": [hashlib.sha256(tst_bytes).digest()],
        }),
        cms.CMSAttribute({
            "type": "signing_certificate_v2",
            "values": [tsp.SigningCertificateV2({
                "certs": [{"cert_hash": hashlib.sha256(cert_der).digest()}],
            })],
        }),
    ])
    signature = tsa_key.sign(
        attrs.untag().dump(),
        padding.PKCS1v15(),
        hashes.SHA256(),
    )
    signer = cms.SignerInfo({
        "version": "v1",
        "sid": {
            "issuer_and_serial_number": {
                "issuer": cert_asn1.issuer,
                "serial_number": cert_asn1.serial_number,
            }
        },
        "digest_algorithm": {"algorithm": "sha256"},
        "signed_attrs": attrs,
        "signature_algorithm": {"algorithm": "rsassa_pkcs1v15"},
        "signature": signature,
    })
    signed_data = cms.SignedData({
        "version": "v3",
        "digest_algorithms": [{"algorithm": "sha256"}],
        "encap_content_info": cms.EncapsulatedContentInfo({
            "content_type": "tst_info",
            "content": tst_info,
        }),
        "certificates": [cert_asn1],
        "signer_infos": [signer],
    })
    token = cms.ContentInfo({
        "content_type": "signed_data",
        "content": signed_data,
    }).dump()
    return token


class ClassicReceiptNestedTimestampV2SerialUniquenessTests(unittest.TestCase):
    def _verify_historical_receipt_key_case(self, *, key_valid_until_utc: str):
        physical, raw_receipt, _ = real_signed_case()
        _resign_physical_manifest_v3(physical)
        raw_receipt, receipt_public_key_bytes = _receipt_for_updated_manifest(
            raw_receipt,
            physical["raw_manifest_bytes"],
        )
        policy_bytes, root_public_key_bytes = _policy_with_receipt_and_physical_signers(
            physical,
            receipt_public_key_bytes,
            receipt_key_valid_until_utc=key_valid_until_utc,
        )
        nested_bundle = canonical_nested_signature_bundle_timestamp_payload_v1(
            physical["raw_manifest_bytes"],
            policy_bytes,
            physical["artifact_bytes_by_sha256"],
            physical["signature_bytes_by_sha256"],
        )

        root, tsa, tsa_key = _certs(gen_time=NESTED_GEN_TIME)
        root_der = root.public_bytes(serialization.Encoding.DER)
        nested_token = _signed_token_with_shared_tsa(
            nested_bundle,
            root=root,
            tsa=tsa,
            tsa_key=tsa_key,
            gen_time=NESTED_GEN_TIME,
            nonce=NESTED_NONCE,
            serial_number=91001,
        )
        receipt_bundle = canonical_classic_receipt_nested_timestamp_payload_v2(
            raw_receipt,
            nested_bundle,
            nested_token,
            manifest_sha256=hashlib.sha256(
                physical["raw_manifest_bytes"]
            ).hexdigest(),
            policy_envelope_sha256=hashlib.sha256(policy_bytes).hexdigest(),
        )
        receipt_token = _signed_token_with_shared_tsa(
            receipt_bundle,
            root=root,
            tsa=tsa,
            tsa_key=tsa_key,
            gen_time=RECEIPT_GEN_TIME,
            nonce=RECEIPT_NONCE,
            serial_number=91002,
        )
        return (
            raw_receipt,
            verify_classic_receipt_nested_timestamp_v2(
                raw_receipt,
                physical["raw_manifest_bytes"],
                policy_bytes,
                physical["artifact_bytes_by_sha256"],
                physical["signature_bytes_by_sha256"],
                nested_token,
                receipt_token,
                pinned_root_public_key_bytes=root_public_key_bytes,
                expected_root_key_id=ROOT_KEY_ID,
                minimum_policy_sequence=POLICY_SEQUENCE,
                pinned_tsa_root_certificate_der=root_der,
                expected_tsa_root_sha256=hashlib.sha256(root_der).hexdigest(),
                expected_tsa_policy_oid=TSA_POLICY_OID,
                expected_nested_nonce=NESTED_NONCE,
                expected_receipt_nonce=RECEIPT_NONCE,
                verification_time=VERIFICATION_TIME,
            )
        )

    def test_historical_receipt_key_rotation_is_accepted_when_timestamp_fits_validity(self):
        raw_receipt, result = self._verify_historical_receipt_key_case(
            key_valid_until_utc="2026-11-23T02:56:01Z",
        )
        self.assertEqual(result.receipt_sha256, hashlib.sha256(raw_receipt).hexdigest())
        self.assertTrue(result.receipt_existence_preclose_verified)
        self.assertEqual(result.status, "RECEIPT_AND_NESTED_EVIDENCE_TIMESTAMPED_NOT_AUTHENTICATED")

    def test_receipt_timestamp_accuracy_upper_bound_must_not_cross_historical_key_expiry(self):
        with patch(
            "origen.classic_receipt_nested_timestamp_v2.verify_independent_provenance",
            return_value=ProvenanceStatus.BLOCKED_PROVENANCE,
        ) as public_gate:
            with self.assertRaisesRegex(
                ValueError,
                "receipt timestamp accuracy upper bound exceeds receipt signer key expiry",
            ):
                self._verify_historical_receipt_key_case(
                    key_valid_until_utc="2026-11-23T02:56:00Z",
                )
        public_gate.assert_not_called()

    def test_two_real_tokens_from_same_tsa_must_not_reuse_serial_number(self):
        physical, raw_receipt, _ = real_signed_case()
        _resign_physical_manifest_v3(physical)
        raw_receipt, receipt_public_key_bytes = _receipt_for_updated_manifest(
            raw_receipt,
            physical["raw_manifest_bytes"],
        )
        policy_bytes, root_public_key_bytes = (
            _policy_with_receipt_and_physical_signers(
                physical,
                receipt_public_key_bytes,
            )
        )
        nested_bundle = canonical_nested_signature_bundle_timestamp_payload_v1(
            physical["raw_manifest_bytes"],
            policy_bytes,
            physical["artifact_bytes_by_sha256"],
            physical["signature_bytes_by_sha256"],
        )

        root, tsa, tsa_key = _certs(gen_time=NESTED_GEN_TIME)
        root_der = root.public_bytes(serialization.Encoding.DER)
        nested_token = _signed_token_with_shared_tsa(
            nested_bundle,
            root=root,
            tsa=tsa,
            tsa_key=tsa_key,
            gen_time=NESTED_GEN_TIME,
            nonce=NESTED_NONCE,
            serial_number=DUPLICATE_TSA_SERIAL,
        )
        receipt_bundle = canonical_classic_receipt_nested_timestamp_payload_v2(
            raw_receipt,
            nested_bundle,
            nested_token,
            manifest_sha256=hashlib.sha256(
                physical["raw_manifest_bytes"]
            ).hexdigest(),
            policy_envelope_sha256=hashlib.sha256(policy_bytes).hexdigest(),
        )
        receipt_token = _signed_token_with_shared_tsa(
            receipt_bundle,
            root=root,
            tsa=tsa,
            tsa_key=tsa_key,
            gen_time=RECEIPT_GEN_TIME,
            nonce=RECEIPT_NONCE,
            serial_number=DUPLICATE_TSA_SERIAL,
        )

        # Prove both CMS tokens are independently valid before testing the
        # cross-token composition invariant.
        first = verify_rfc3161_timestamp_token(
            nested_token,
            nested_bundle,
            pinned_tsa_root_certificate_der=root_der,
            expected_tsa_root_sha256=hashlib.sha256(root_der).hexdigest(),
            verification_time=VERIFICATION_TIME,
            expected_nonce=NESTED_NONCE,
        )
        second = verify_rfc3161_timestamp_token(
            receipt_token,
            receipt_bundle,
            pinned_tsa_root_certificate_der=root_der,
            expected_tsa_root_sha256=hashlib.sha256(root_der).hexdigest(),
            verification_time=VERIFICATION_TIME,
            expected_nonce=RECEIPT_NONCE,
        )
        self.assertEqual(first.serial_number, second.serial_number)
        self.assertEqual(first.tsa_certificate_sha256, second.tsa_certificate_sha256)
        self.assertEqual(first.tsa_root_certificate_sha256, second.tsa_root_certificate_sha256)
        self.assertTrue(
            set(first.tsa_identity_sha256s).intersection(
                second.tsa_identity_sha256s
            )
        )
        self.assertNotEqual(first.gen_time_utc, second.gen_time_utc)
        self.assertNotEqual(NESTED_NONCE, RECEIPT_NONCE)

        with self.assertRaisesRegex(
            ValueError,
            "RFC3161 serial number must be unique for the same TSA identity",
        ):
            verify_classic_receipt_nested_timestamp_v2(
                raw_receipt,
                physical["raw_manifest_bytes"],
                policy_bytes,
                physical["artifact_bytes_by_sha256"],
                physical["signature_bytes_by_sha256"],
                nested_token,
                receipt_token,
                pinned_root_public_key_bytes=root_public_key_bytes,
                expected_root_key_id=ROOT_KEY_ID,
                minimum_policy_sequence=POLICY_SEQUENCE,
                pinned_tsa_root_certificate_der=root_der,
                expected_tsa_root_sha256=hashlib.sha256(root_der).hexdigest(),
                expected_tsa_policy_oid=TSA_POLICY_OID,
                expected_nested_nonce=NESTED_NONCE,
                expected_receipt_nonce=RECEIPT_NONCE,
                verification_time=VERIFICATION_TIME,
            )


if __name__ == "__main__":
    unittest.main()
