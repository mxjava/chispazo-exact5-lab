"""Receipt-inclusive RFC 3161 sidecar composition for Classic evidence.

V2 retains the V1 nested-signature timestamp proof, then timestamps a second
domain-separated envelope containing the exact receipt bytes, exact V1 bundle
bytes, and exact first timestamp-token DER. The second timestamp therefore
proves that the signed receipt and the already-timestamped nested evidence
package co-existed before the Classic close. This remains diagnostic only:
deployment roots, clock, revocation, ledger inclusion and custody are not
independently provisioned here.
"""
from __future__ import annotations

import base64
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timedelta

from .classic_receipt_nested_timestamp_composition_v1 import (
    _bind_receipt_to_classic_manifest,
)
from .independent_trust_adapter import (
    ProvenanceStatus,
    verify_independent_provenance,
)
from .nested_signature_bundle_timestamp_v1 import (
    MAX_BUNDLE_BYTES,
    NestedSignatureBundleTimestampInspectionV1,
    _snapshot_artifact_bytes,
    _snapshot_signature_bytes,
    _validate_policy_oid,
    canonical_nested_signature_bundle_timestamp_payload_v1,
    verify_nested_signature_bundle_timestamp_v1,
)
from .physical_evidence_manifest_v1 import (
    MAX_PHYSICAL_MANIFEST_BYTES,
    parse_unverified_physical_manifest,
)
from .physical_evidence_verifier_v2 import (
    CLASSIC_PHYSICAL_POLICY_DOMAIN,
    _utc_instant,
)
from .rfc3161_tsa_verifier_v1 import (
    MAX_TOKEN_BYTES,
    RFC3161Inspection,
    verify_rfc3161_timestamp_token,
)
from .trust_policy_envelope_v1 import MAX_POLICY_BYTES
from .trust_policy_envelope_v3 import verify_signed_trust_policy_v3
from .trust_receipt_v1 import MAX_TRUST_RECEIPT_BYTES, parse_unverified_receipt
from .receipt_policy_integration_v3 import verify_receipt_role_authorization_v3
from .trust_verifier_v1 import verify_receipt_attestation

SCHEMA_VERSION_V2 = "origen.classic-receipt-nested-timestamp.v2"
MAX_RECEIPT_TIMESTAMP_BUNDLE_BYTES = 20 * 1024 * 1024


@dataclass(frozen=True, slots=True)
class ClassicReceiptNestedTimestampInspectionV2:
    receipt_sha256: str
    nested_bundle_sha256: str
    nested_timestamp_token_sha256: str
    receipt_timestamp_bundle_sha256: str
    receipt_timestamp_token_sha256: str
    policy_envelope_sha256: str
    manifest_sha256: str
    policy_sequence: int
    nested_timestamp: NestedSignatureBundleTimestampInspectionV1
    receipt_timestamp: RFC3161Inspection
    receipt_claimed_signed_at_utc: datetime
    receipt_timestamp_accuracy_lower_bound_utc: datetime
    receipt_timestamp_accuracy_upper_bound_utc: datetime
    receipt_existence_preclose_verified: bool
    provenance_status: ProvenanceStatus
    status: str
    remaining_blockers: tuple[str, ...]


def canonical_classic_receipt_nested_timestamp_payload_v2(
    original_receipt_bytes: bytes,
    nested_bundle_bytes: bytes,
    nested_timestamp_token_der: bytes,
    *,
    manifest_sha256: str,
    policy_envelope_sha256: str,
) -> bytes:
    """Build the exact V2 sidecar; token two is deliberately not self-included."""
    for value, label, maximum in (
        (original_receipt_bytes, "original_receipt_bytes", MAX_TRUST_RECEIPT_BYTES),
        (nested_bundle_bytes, "nested_bundle_bytes", MAX_BUNDLE_BYTES),
        (nested_timestamp_token_der, "nested_timestamp_token_der", MAX_TOKEN_BYTES),
    ):
        if type(value) is not bytes or not 1 <= len(value) <= maximum:
            raise ValueError(f"{label} must be non-empty exact bytes within its size limit")
    for value, label in (
        (manifest_sha256, "manifest_sha256"),
        (policy_envelope_sha256, "policy_envelope_sha256"),
    ):
        if (
            type(value) is not str
            or len(value) != 64
            or any(ch not in "0123456789abcdef" for ch in value)
        ):
            raise ValueError(f"{label} must be lowercase SHA-256 hex")

    document = {
        "schema_version": SCHEMA_VERSION_V2,
        "policy_domain": CLASSIC_PHYSICAL_POLICY_DOMAIN,
        "manifest_sha256": manifest_sha256,
        "policy_envelope_sha256": policy_envelope_sha256,
        "receipt_sha256": hashlib.sha256(original_receipt_bytes).hexdigest(),
        "receipt_bytes_b64": base64.b64encode(original_receipt_bytes).decode("ascii"),
        "nested_bundle_sha256": hashlib.sha256(nested_bundle_bytes).hexdigest(),
        "nested_bundle_bytes_b64": base64.b64encode(nested_bundle_bytes).decode("ascii"),
        "nested_timestamp_token_sha256": hashlib.sha256(
            nested_timestamp_token_der
        ).hexdigest(),
        "nested_timestamp_token_der_b64": base64.b64encode(
            nested_timestamp_token_der
        ).decode("ascii"),
    }
    payload = json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")
    if len(payload) > MAX_RECEIPT_TIMESTAMP_BUNDLE_BYTES:
        raise ValueError("receipt-inclusive timestamp bundle exceeds the size limit")
    return payload


def verify_classic_receipt_nested_timestamp_v2(
    original_receipt_bytes: bytes,
    original_manifest_bytes: bytes,
    signed_policy_envelope_bytes: bytes,
    artifact_bytes_by_sha256: dict[str, bytes],
    signature_bytes_by_sha256: dict[str, bytes],
    nested_timestamp_token_der: bytes,
    receipt_timestamp_token_der: bytes,
    *,
    pinned_root_public_key_bytes: bytes,
    expected_root_key_id: str,
    minimum_policy_sequence: int,
    pinned_tsa_root_certificate_der: bytes,
    expected_tsa_root_sha256: str,
    expected_tsa_policy_oid: str,
    expected_nested_nonce: int,
    expected_receipt_nonce: int,
    verification_time: datetime,
):
    """Verify receipt + nested evidence, timestamp their exact combined bytes, then BLOCK.

    Two distinct RFC 3161 tokens are required. Token one timestamps the exact
    policy/manifest/artifact/signature bundle. Token two timestamps a canonical
    envelope containing the exact receipt bytes, exact token-one bundle bytes,
    and exact token-one DER. Token two must be strictly later than token one's
    accuracy upper bound and strictly before the Classic close.
    """
    if type(original_receipt_bytes) is not bytes or not 1 <= len(original_receipt_bytes) <= MAX_TRUST_RECEIPT_BYTES:
        raise ValueError("original_receipt_bytes must be exact bounded non-empty bytes")
    if type(original_manifest_bytes) is not bytes or not 1 <= len(original_manifest_bytes) <= MAX_PHYSICAL_MANIFEST_BYTES:
        raise ValueError("original_manifest_bytes must be exact bounded non-empty bytes")
    if type(signed_policy_envelope_bytes) is not bytes or not 1 <= len(signed_policy_envelope_bytes) <= MAX_POLICY_BYTES:
        raise ValueError("signed_policy_envelope_bytes must be exact bounded non-empty bytes")
    for token, label in (
        (nested_timestamp_token_der, "nested_timestamp_token_der"),
        (receipt_timestamp_token_der, "receipt_timestamp_token_der"),
    ):
        if type(token) is not bytes or not 1 <= len(token) <= MAX_TOKEN_BYTES:
            raise ValueError(f"{label} must be exact bounded non-empty bytes")
    for nonce, label in (
        (expected_nested_nonce, "expected_nested_nonce"),
        (expected_receipt_nonce, "expected_receipt_nonce"),
    ):
        if type(nonce) is not int or not 1 <= nonce <= (1 << 63) - 1:
            raise ValueError(f"{label} must be an exact positive signed-64-bit integer")
    if expected_nested_nonce == expected_receipt_nonce:
        raise ValueError("nested and receipt timestamp nonces must be distinct")

    verified_at = _utc_instant(verification_time, "verification_time")
    expected_oid = _validate_policy_oid(expected_tsa_policy_oid)

    # Snapshot caller-owned maps once. All subsequent builders/verifiers receive
    # only these private dictionaries containing immutable byte strings.
    receipt = parse_unverified_receipt(original_receipt_bytes)
    manifest = parse_unverified_physical_manifest(original_manifest_bytes)
    artifacts = _snapshot_artifact_bytes(artifact_bytes_by_sha256, manifest)
    signatures = _snapshot_signature_bytes(signature_bytes_by_sha256, manifest)

    policy = verify_signed_trust_policy_v3(
        signed_policy_envelope_bytes,
        pinned_root_public_key_bytes=pinned_root_public_key_bytes,
        expected_root_key_id=expected_root_key_id,
        expected_policy_domain=CLASSIC_PHYSICAL_POLICY_DOMAIN,
        minimum_policy_sequence=minimum_policy_sequence,
        verification_time=verified_at,
    )
    verified_receipt = verify_receipt_attestation(
        original_receipt_bytes,
        policy.policy,
        verification_time=verified_at,
    )
    if verified_receipt.receipt.raw_sha256 != receipt.raw_sha256:
        raise RuntimeError("receipt verifier did not bind the exact original receipt bytes")
    verify_receipt_role_authorization_v3(policy, verified_receipt)
    _bind_receipt_to_classic_manifest(
        verified_receipt.receipt, manifest, original_manifest_bytes
    )

    nested_bundle_bytes = canonical_nested_signature_bundle_timestamp_payload_v1(
        original_manifest_bytes,
        signed_policy_envelope_bytes,
        artifacts,
        signatures,
    )
    nested_timestamp = verify_nested_signature_bundle_timestamp_v1(
        original_manifest_bytes,
        signed_policy_envelope_bytes,
        artifacts,
        signatures,
        nested_timestamp_token_der,
        pinned_root_public_key_bytes=pinned_root_public_key_bytes,
        expected_root_key_id=expected_root_key_id,
        minimum_policy_sequence=minimum_policy_sequence,
        pinned_tsa_root_certificate_der=pinned_tsa_root_certificate_der,
        expected_tsa_root_sha256=expected_tsa_root_sha256,
        expected_tsa_policy_oid=expected_oid,
        expected_nonce=expected_nested_nonce,
        verification_time=verified_at,
    )
    nested_bundle_sha256 = hashlib.sha256(nested_bundle_bytes).hexdigest()
    nested_token_sha256 = hashlib.sha256(nested_timestamp_token_der).hexdigest()
    manifest_sha256 = hashlib.sha256(original_manifest_bytes).hexdigest()
    policy_sha256 = hashlib.sha256(signed_policy_envelope_bytes).hexdigest()
    if nested_timestamp.provenance_status is not ProvenanceStatus.BLOCKED_PROVENANCE:
        raise RuntimeError("nested timestamp verifier returned an unexpected provenance status")
    if nested_timestamp.bundle_sha256 != nested_bundle_sha256:
        raise RuntimeError("nested timestamp verifier did not bind the exact canonical bundle bytes")
    if nested_timestamp.timestamp_token_sha256 != nested_token_sha256:
        raise RuntimeError("nested timestamp verifier did not bind the exact first token bytes")
    if nested_timestamp.manifest_sha256 != manifest_sha256:
        raise RuntimeError("nested timestamp verifier did not bind the exact manifest bytes")
    if nested_timestamp.policy_envelope_sha256 != policy_sha256:
        raise RuntimeError("nested timestamp verifier did not bind the exact policy bytes")

    close_at = _utc_instant(
        datetime.fromisoformat(manifest.target.draw_close_at_utc.replace("Z", "+00:00")),
        "manifest Classic close",
    )
    nested_upper = _utc_instant(
        nested_timestamp.accuracy_upper_bound_utc,
        "nested timestamp accuracy upper bound",
    )
    nested_close = _utc_instant(
        nested_timestamp.classic_draw_close_at_utc,
        "nested timestamp Classic close",
    )
    if nested_close != close_at or nested_upper >= close_at:
        raise ValueError("nested timestamp is not bound strictly before the exact Classic close")

    receipt_bundle_bytes = canonical_classic_receipt_nested_timestamp_payload_v2(
        original_receipt_bytes,
        nested_bundle_bytes,
        nested_timestamp_token_der,
        manifest_sha256=manifest_sha256,
        policy_envelope_sha256=policy_sha256,
    )
    receipt_bundle_sha256 = hashlib.sha256(receipt_bundle_bytes).hexdigest()
    receipt_timestamp = verify_rfc3161_timestamp_token(
        receipt_timestamp_token_der,
        receipt_bundle_bytes,
        pinned_tsa_root_certificate_der=pinned_tsa_root_certificate_der,
        expected_tsa_root_sha256=expected_tsa_root_sha256,
        verification_time=verified_at,
        expected_nonce=expected_receipt_nonce,
    )
    if type(nested_timestamp.timestamp) is not RFC3161Inspection or type(receipt_timestamp) is not RFC3161Inspection:
        raise RuntimeError("RFC3161 verifier returned an unexpected inspection type")
    shared_tsa_identities = set(
        nested_timestamp.timestamp.tsa_identity_sha256s
    ).intersection(receipt_timestamp.tsa_identity_sha256s)
    if (
        shared_tsa_identities
        and nested_timestamp.timestamp.serial_number == receipt_timestamp.serial_number
    ):
        raise ValueError(
            "RFC3161 serial number must be unique for the same TSA identity"
        )
    if receipt_timestamp.policy_oid != expected_oid:
        raise ValueError("receipt RFC 3161 policy OID does not match the pinned expectation")
    if (
        receipt_timestamp.provenance_status != "BLOCKED_PROVENANCE"
        or type(receipt_timestamp.nonce_verified) is not bool
        or receipt_timestamp.nonce_verified is not True
    ):
        raise RuntimeError("receipt RFC 3161 verifier did not return the nonce-verified blocked status")
    if (
        type(receipt_timestamp.accuracy_microseconds) is not int
        or receipt_timestamp.accuracy_microseconds < 0
    ):
        raise ValueError("receipt RFC 3161 accuracy is required for a bounded time interval")
    if receipt_timestamp.token_sha256 != hashlib.sha256(receipt_timestamp_token_der).hexdigest():
        raise RuntimeError("receipt RFC 3161 verifier did not bind the exact second token bytes")
    if receipt_timestamp.message_imprint_algorithm != "sha256":
        raise ValueError("receipt RFC 3161 message imprint must use SHA-256")
    if receipt_timestamp.message_imprint_hex != receipt_bundle_sha256:
        raise RuntimeError("receipt RFC 3161 token does not imprint the exact receipt-inclusive bundle")

    receipt_gen_time = _utc_instant(
        receipt_timestamp.gen_time_utc,
        "receipt RFC 3161 genTime",
    )
    receipt_accuracy = timedelta(microseconds=receipt_timestamp.accuracy_microseconds)
    receipt_lower = receipt_gen_time - receipt_accuracy
    receipt_upper = receipt_gen_time + receipt_accuracy
    if receipt_lower <= nested_upper:
        raise ValueError("receipt-inclusive timestamp must be strictly later than the nested bundle timestamp interval")
    if receipt_upper >= close_at:
        raise ValueError("receipt-inclusive timestamp accuracy upper bound must be strictly before Classic close")
    if receipt_lower < policy.issued_at_utc or receipt_lower < policy.not_before_utc:
        raise ValueError("receipt-inclusive timestamp interval precedes signed policy effectiveness")
    if receipt_upper >= policy.expires_at_utc:
        raise ValueError("receipt-inclusive timestamp interval crosses signed policy expiry")

    # A non-revoked receipt key may be historically expired at verification
    # time after an authorized rollover. The current verification clock is not
    # a substitute for the signed key interval: bind the exact receipt bytes to
    # the independently verified RFC3161 interval and require that complete
    # interval to fit within the historical key's signed validity window.
    receipt_signer_keys = tuple(
        key for key in policy.policy.issuer_keys
        if key.issuer_id == verified_receipt.verified_issuer_id
        and key.key_id == verified_receipt.verified_key_id
    )
    if len(receipt_signer_keys) != 1:
        raise RuntimeError(
            "verified receipt issuer/key does not resolve to exactly one signed policy key"
        )
    receipt_signer_key = receipt_signer_keys[0]
    if receipt_upper > receipt_signer_key.valid_until_utc:
        raise ValueError(
            "receipt timestamp accuracy upper bound exceeds receipt signer key expiry"
        )
    if receipt_lower < receipt_signer_key.valid_from_utc:
        raise ValueError(
            "receipt timestamp accuracy lower bound precedes receipt signer key activation"
        )

    signed_at_text = verified_receipt.receipt.attestation.signed_at_utc
    if type(signed_at_text) is not str or not signed_at_text.endswith("Z"):
        raise ValueError("receipt attestation signed_at_utc must be canonical UTC")
    try:
        signed_at_value = datetime.fromisoformat(signed_at_text[:-1] + "+00:00")
    except ValueError as exc:
        raise ValueError("receipt attestation signed_at_utc is invalid") from exc
    claimed_signed_at = _utc_instant(
        signed_at_value,
        "receipt attestation signed_at_utc",
    )
    if claimed_signed_at > receipt_upper:
        raise ValueError(
            "signed_at_utc claim is later than receipt timestamp upper bound"
        )

    # The public gate is deliberately last. It cannot authenticate; its exact
    # BLOCKED result is a required safety invariant, not a positive claim.
    provenance = verify_independent_provenance(original_receipt_bytes)
    if type(provenance) is not ProvenanceStatus or provenance is not ProvenanceStatus.BLOCKED_PROVENANCE:
        raise RuntimeError("public independent provenance boundary returned an unexpected status")

    blockers = tuple(dict.fromkeys((
        *nested_timestamp.remaining_blockers,
        "RECEIPT_INCLUSIVE_TIMESTAMP_BUNDLE_NOT_YET_COMMITTED_IN_LEDGER_V3",
        "RECEIPT_TIMESTAMP_TSA_ROOT_AND_CLOCK_REMAIN_CALLER_SUPPLIED",
        "GLOBAL_TSA_SERIAL_UNIQUENESS_NOT_VERIFIABLE_WITHOUT_AUTHENTICATED_TSA_LOG",
        "RECEIPT_SIGNED_AT_UTC_REMAINS_A_SIGNED_CLAIM_NOT_AN_EXACT_SIGNING_TIME",
        "NO_PROVIDER_CAS_OR_AUTHENTIC_PROVISIONING_IS_COMPOSED_HERE",
        "INDEPENDENT_CUSTODY_IDENTITY_AND_RETENTION_NOT_VERIFIED",
    )))
    return ClassicReceiptNestedTimestampInspectionV2(
        receipt_sha256=hashlib.sha256(original_receipt_bytes).hexdigest(),
        nested_bundle_sha256=nested_bundle_sha256,
        nested_timestamp_token_sha256=nested_token_sha256,
        receipt_timestamp_bundle_sha256=receipt_bundle_sha256,
        receipt_timestamp_token_sha256=hashlib.sha256(receipt_timestamp_token_der).hexdigest(),
        policy_envelope_sha256=policy_sha256,
        manifest_sha256=manifest_sha256,
        policy_sequence=policy.policy_sequence,
        nested_timestamp=nested_timestamp,
        receipt_timestamp=receipt_timestamp,
        receipt_claimed_signed_at_utc=claimed_signed_at,
        receipt_timestamp_accuracy_lower_bound_utc=receipt_lower,
        receipt_timestamp_accuracy_upper_bound_utc=receipt_upper,
        receipt_existence_preclose_verified=True,
        provenance_status=provenance,
        status="RECEIPT_AND_NESTED_EVIDENCE_TIMESTAMPED_NOT_AUTHENTICATED",
        remaining_blockers=blockers,
    )
