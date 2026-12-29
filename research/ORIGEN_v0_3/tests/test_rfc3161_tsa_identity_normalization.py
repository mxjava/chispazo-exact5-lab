"""End-to-end RFC3161 serial-identity normalization across TSA key rollover."""

from __future__ import annotations

import hashlib
import unittest
from datetime import timedelta

from asn1crypto import cms, tsp, x509 as asn1_x509
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

from origen.classic_receipt_nested_timestamp_v2 import (
    canonical_classic_receipt_nested_timestamp_payload_v2,
    verify_classic_receipt_nested_timestamp_v2,
)
from origen.nested_signature_bundle_timestamp_v1 import (
    canonical_nested_signature_bundle_timestamp_payload_v1,
)
from origen.rfc3161_tsa_verifier_v1 import verify_rfc3161_timestamp_token
from test_classic_receipt_nested_timestamp_v2_real_signatures import (
    VERIFICATION_TIME,
    real_signed_case,
)
from test_classic_receipt_nested_timestamp_v2_tsa_serial_uniqueness import (
    DUPLICATE_TSA_SERIAL,
    NESTED_GEN_TIME,
    NESTED_NONCE,
    RECEIPT_GEN_TIME,
    RECEIPT_NONCE,
    TSA_POLICY_OID,
    _policy_with_receipt_and_physical_signers,
    _receipt_for_updated_manifest,
    _resign_physical_manifest_v3,
)
from test_receipt_policy_integration_v3 import POLICY_SEQUENCE, ROOT_KEY_ID


def _root_and_same_subject_tsa_rollover():
    """Issue two TSA signer certs with one stable subject under one root."""
    root_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    root_name = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "Synthetic TSA Root"),
    ])
    root = (
        x509.CertificateBuilder()
        .subject_name(root_name)
        .issuer_name(root_name)
        .public_key(root_key.public_key())
        .serial_number(100)
        .not_valid_before(NESTED_GEN_TIME - timedelta(days=30))
        .not_valid_after(NESTED_GEN_TIME + timedelta(days=365))
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=False,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .sign(root_key, hashes.SHA256())
    )
    tsa_subject = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "Synthetic TSA"),
    ])

    def issue(serial_number):
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        certificate = (
            x509.CertificateBuilder()
            .subject_name(tsa_subject)
            .issuer_name(root.subject)
            .public_key(key.public_key())
            .serial_number(serial_number)
            .not_valid_before(NESTED_GEN_TIME - timedelta(days=1))
            .not_valid_after(NESTED_GEN_TIME + timedelta(days=30))
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(
                x509.KeyUsage(
                    digital_signature=True,
                    content_commitment=False,
                    key_encipherment=False,
                    data_encipherment=False,
                    key_agreement=False,
                    key_cert_sign=False,
                    crl_sign=False,
                    encipher_only=False,
                    decipher_only=False,
                ),
                critical=True,
            )
            .add_extension(
                x509.ExtendedKeyUsage([ExtendedKeyUsageOID.TIME_STAMPING]),
                critical=True,
            )
            .sign(root_key, hashes.SHA256())
        )
        return certificate, key

    first_certificate, first_key = issue(200)
    second_certificate, second_key = issue(201)
    return root, first_certificate, first_key, second_certificate, second_key


def _signed_token(data, *, tsa, tsa_key, gen_time, nonce, include_tsa_name):
    tst_fields = {
        "version": "v1",
        "policy": TSA_POLICY_OID,
        "message_imprint": {
            "hash_algorithm": {"algorithm": "sha256"},
            "hashed_message": hashlib.sha256(data).digest(),
        },
        "serial_number": DUPLICATE_TSA_SERIAL,
        "gen_time": gen_time,
        "nonce": nonce,
        "accuracy": {"millis": 100},
    }
    if include_tsa_name:
        cert_asn1 = asn1_x509.Certificate.load(
            tsa.public_bytes(serialization.Encoding.DER),
            strict=True,
        )
        tst_fields["tsa"] = asn1_x509.GeneralName(
            name="directory_name",
            value=cert_asn1["tbs_certificate"]["subject"],
        )
    tst_info = tsp.TSTInfo(tst_fields)
    tst_bytes = tst_info.dump()
    cert_der = tsa.public_bytes(serialization.Encoding.DER)
    cert_asn1 = asn1_x509.Certificate.load(cert_der, strict=True)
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
    signature = tsa_key.sign(attrs.untag().dump(), padding.PKCS1v15(), hashes.SHA256())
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
    return cms.ContentInfo({
        "content_type": "signed_data",
        "content": signed_data,
    }).dump()


class RFC3161TsaIdentityNormalizationTests(unittest.TestCase):
    def test_same_tsa_serial_collision_rejected_across_optional_tsa_name_encoding_change(self):
        physical, raw_receipt, _ = real_signed_case()
        _resign_physical_manifest_v3(physical)
        raw_receipt, receipt_public_key_bytes = _receipt_for_updated_manifest(
            raw_receipt,
            physical["raw_manifest_bytes"],
        )
        policy_bytes, root_public_key_bytes = _policy_with_receipt_and_physical_signers(
            physical,
            receipt_public_key_bytes,
        )
        nested_bundle = canonical_nested_signature_bundle_timestamp_payload_v1(
            physical["raw_manifest_bytes"],
            policy_bytes,
            physical["artifact_bytes_by_sha256"],
            physical["signature_bytes_by_sha256"],
        )

        root, tsa_v1, key_v1, tsa_v2, key_v2 = _root_and_same_subject_tsa_rollover()
        root_der = root.public_bytes(serialization.Encoding.DER)
        root_sha256 = hashlib.sha256(root_der).hexdigest()
        nested_token = _signed_token(
            nested_bundle,
            tsa=tsa_v1,
            tsa_key=key_v1,
            gen_time=NESTED_GEN_TIME,
            nonce=NESTED_NONCE,
            include_tsa_name=False,
        )
        receipt_bundle = canonical_classic_receipt_nested_timestamp_payload_v2(
            raw_receipt,
            nested_bundle,
            nested_token,
            manifest_sha256=hashlib.sha256(physical["raw_manifest_bytes"]).hexdigest(),
            policy_envelope_sha256=hashlib.sha256(policy_bytes).hexdigest(),
        )
        receipt_token = _signed_token(
            receipt_bundle,
            tsa=tsa_v2,
            tsa_key=key_v2,
            gen_time=RECEIPT_GEN_TIME,
            nonce=RECEIPT_NONCE,
            include_tsa_name=True,
        )

        first = verify_rfc3161_timestamp_token(
            nested_token,
            nested_bundle,
            pinned_tsa_root_certificate_der=root_der,
            expected_tsa_root_sha256=root_sha256,
            verification_time=VERIFICATION_TIME,
            expected_nonce=NESTED_NONCE,
        )
        second = verify_rfc3161_timestamp_token(
            receipt_token,
            receipt_bundle,
            pinned_tsa_root_certificate_der=root_der,
            expected_tsa_root_sha256=root_sha256,
            verification_time=VERIFICATION_TIME,
            expected_nonce=RECEIPT_NONCE,
        )
        self.assertEqual(first.serial_number, second.serial_number)
        self.assertNotEqual(first.tsa_certificate_sha256, second.tsa_certificate_sha256)
        self.assertEqual(tsa_v1.subject, tsa_v2.subject)
        self.assertTrue(set(first.tsa_identity_sha256s).intersection(second.tsa_identity_sha256s))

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
                expected_tsa_root_sha256=root_sha256,
                expected_tsa_policy_oid=TSA_POLICY_OID,
                expected_nested_nonce=NESTED_NONCE,
                expected_receipt_nonce=RECEIPT_NONCE,
                verification_time=VERIFICATION_TIME,
            )


if __name__ == "__main__":
    unittest.main()
