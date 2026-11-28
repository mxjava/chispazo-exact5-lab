"""Fail-closed composition of a V3 policy, receipt attestation and RFC 3161 bundle.

The RFC 3161 sidecar timestamps the exact policy, manifest, artifacts and nested
signatures. It does NOT include the receipt bytes. Therefore this module verifies
the receipt's Ed25519 attestation relative to the same V3 policy, but never claims
that the receipt itself existed before Classic close. All deployment pins and
the verification clock remain caller-supplied; provenance always remains blocked.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from .independent_trust_adapter import ProvenanceStatus, verify_independent_provenance
from .nested_signature_bundle_timestamp_v1 import (
    NestedSignatureBundleTimestampInspectionV1,
    verify_nested_signature_bundle_timestamp_v1,
)
from .physical_evidence_manifest_v1 import parse_unverified_physical_manifest
from .physical_evidence_verifier_v2 import CLASSIC_PHYSICAL_POLICY_DOMAIN, _utc_instant
from .trust_policy_envelope_v3 import verify_signed_trust_policy_v3
from .trust_receipt_v1 import MAX_TRUST_RECEIPT_BYTES, parse_unverified_receipt
from .trust_verifier_v1 import verify_receipt_attestation

_MANIFEST_ARTIFACT_TYPE = "PHYSICAL-EVIDENCE-MANIFEST"
_MEXICO_CITY = ZoneInfo("America/Mexico_City")


@dataclass(frozen=True, slots=True)
class ClassicReceiptTimestampCompositionV1:
    receipt_sha256: str
    receipt_attestation_payload_sha256: str
    receipt_issuer_id: str
    receipt_key_id: str
    receipt_claimed_signed_at_utc: datetime
    policy_envelope_sha256: str
    policy_sequence: int
    timestamp_bundle: NestedSignatureBundleTimestampInspectionV1
    receipt_existence_by_timestamp_status: str
    provenance_status: ProvenanceStatus
    status: str
    remaining_blockers: tuple[str, ...]


def _utc_claim(value: str, label: str) -> datetime:
    if type(value) is not str or not value.endswith("Z"):
        raise ValueError(f"{label} must be a canonical UTC timestamp")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ValueError(f"{label} is not a valid UTC timestamp") from exc
    if parsed.utcoffset() is None:
        raise ValueError(f"{label} must be timezone-aware")
    return parsed


def _bind_receipt_to_classic_manifest(receipt, manifest, raw_manifest: bytes) -> None:
    if receipt.target.modality != "CLASSIC" or manifest.target.modality != "CLASSIC":
        raise ValueError("receipt/timestamp composition accepts CLASSIC only")
    if receipt.target.contest_id != manifest.target.contest_id:
        raise ValueError("receipt and physical manifest contest IDs differ")
    if receipt.target.draw_close_at_utc != manifest.target.draw_close_at_utc:
        raise ValueError("receipt and physical manifest close timestamps differ")

    close_at = _utc_claim(manifest.target.draw_close_at_utc, "Classic draw close")
    local_close = close_at.astimezone(_MEXICO_CITY)
    if (local_close.hour, local_close.minute, local_close.second, local_close.microsecond) != (21, 0, 0, 0):
        raise ValueError("CLASSIC draw close must be exactly 21:00 America/Mexico_City")

    receipt_by_type = {item.artifact_type: item for item in receipt.artifacts}
    if len(receipt_by_type) != len(receipt.artifacts):
        raise ValueError("receipt contains duplicate artifact types")
    manifest_by_type = {item.artifact_type: item for item in manifest.artifacts}
    if len(manifest_by_type) != len(manifest.artifacts):
        raise ValueError("physical manifest contains duplicate artifact types")
    if set(receipt_by_type) != set(manifest_by_type) | {_MANIFEST_ARTIFACT_TYPE}:
        raise ValueError("receipt artifact types do not exactly match manifest plus manifest record")

    manifest_digest = hashlib.sha256(raw_manifest).hexdigest()
    manifest_claim = receipt_by_type[_MANIFEST_ARTIFACT_TYPE]
    if (
        manifest_claim.sha256 != manifest_digest
        or manifest_claim.byte_length != len(raw_manifest)
        or manifest_claim.contest_id != manifest.target.contest_id
    ):
        raise ValueError("receipt does not bind the exact original physical manifest bytes")

    for artifact_type, claim in manifest_by_type.items():
        receipt_claim = receipt_by_type[artifact_type]
        if (
            receipt_claim.sha256 != claim.sha256
            or receipt_claim.byte_length != claim.byte_length
            or receipt_claim.contest_id != claim.contest_id
        ):
            raise ValueError(f"receipt and manifest artifact claims differ: {artifact_type}")


def verify_classic_receipt_with_nested_timestamp_v1(
    original_receipt_bytes: bytes,
    original_manifest_bytes: bytes,
    signed_policy_envelope_bytes: bytes,
    artifact_bytes_by_sha256: dict[str, bytes],
    signature_bytes_by_sha256: dict[str, bytes],
    timestamp_token_der: bytes,
    *,
    pinned_root_public_key_bytes: bytes,
    expected_root_key_id: str,
    minimum_policy_sequence: int,
    pinned_tsa_root_certificate_der: bytes,
    expected_tsa_root_sha256: str,
    expected_tsa_policy_oid: str,
    expected_nonce: int,
    verification_time: datetime,
) -> ClassicReceiptTimestampCompositionV1:
    """Verify receipt signature + pre-close nested-signature timestamp, then BLOCK.

    Receipt bytes are deliberately not represented as timestamped by the nested
    bundle sidecar. The returned receipt_existence_by_timestamp_status is always
    NOT_PROVEN. This function is diagnostic only and has no provider CAS path.
    """
    if type(original_receipt_bytes) is not bytes or not 1 <= len(original_receipt_bytes) <= MAX_TRUST_RECEIPT_BYTES:
        raise ValueError("original_receipt_bytes must be exact bounded non-empty bytes")
    if type(original_manifest_bytes) is not bytes or not original_manifest_bytes:
        raise ValueError("original_manifest_bytes must be exact non-empty bytes")
    if type(signed_policy_envelope_bytes) is not bytes or not signed_policy_envelope_bytes:
        raise ValueError("signed_policy_envelope_bytes must be exact non-empty bytes")

    verified_at = _utc_instant(verification_time, "verification_time")
    parsed_receipt = parse_unverified_receipt(original_receipt_bytes)
    manifest = parse_unverified_physical_manifest(original_manifest_bytes)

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
    if verified_receipt.receipt.raw_sha256 != parsed_receipt.raw_sha256:
        raise RuntimeError("receipt verifier returned a different parsed receipt")
    _bind_receipt_to_classic_manifest(
        verified_receipt.receipt, manifest, original_manifest_bytes
    )

    timestamp_result = verify_nested_signature_bundle_timestamp_v1(
        original_manifest_bytes,
        signed_policy_envelope_bytes,
        artifact_bytes_by_sha256,
        signature_bytes_by_sha256,
        timestamp_token_der,
        pinned_root_public_key_bytes=pinned_root_public_key_bytes,
        expected_root_key_id=expected_root_key_id,
        minimum_policy_sequence=minimum_policy_sequence,
        pinned_tsa_root_certificate_der=pinned_tsa_root_certificate_der,
        expected_tsa_root_sha256=expected_tsa_root_sha256,
        expected_tsa_policy_oid=expected_tsa_policy_oid,
        expected_nonce=expected_nonce,
        verification_time=verified_at,
    )
    if timestamp_result.provenance_status is not ProvenanceStatus.BLOCKED_PROVENANCE:
        raise RuntimeError("nested timestamp verifier returned an unexpected provenance status")
    if timestamp_result.manifest_sha256 != hashlib.sha256(original_manifest_bytes).hexdigest():
        raise RuntimeError("nested timestamp verifier did not bind the exact manifest bytes")
    if timestamp_result.policy_envelope_sha256 != hashlib.sha256(signed_policy_envelope_bytes).hexdigest():
        raise RuntimeError("nested timestamp verifier did not bind the exact policy bytes")
    if timestamp_result.accuracy_upper_bound_utc >= timestamp_result.classic_draw_close_at_utc:
        raise RuntimeError("nested timestamp accuracy upper bound is not strictly pre-close")

    provenance = verify_independent_provenance(original_receipt_bytes)
    if type(provenance) is not ProvenanceStatus or provenance is not ProvenanceStatus.BLOCKED_PROVENANCE:
        raise RuntimeError("public independent provenance boundary returned an unexpected status")

    blockers = tuple(dict.fromkeys((
        *timestamp_result.remaining_blockers,
        "RECEIPT_BYTES_NOT_INCLUDED_IN_NESTED_SIGNATURE_RFC3161_BUNDLE",
        "RECEIPT_ATTESTATION_SIGNED_AT_IS_A_SIGNED_CLAIM_NOT_INDEPENDENT_TIME_EVIDENCE",
        "ROOT_ANCHOR_AND_VERIFICATION_CLOCK_REMAIN_CALLER_SUPPLIED",
        "NO_PROVIDER_CAS_OR_AUTHENTIC_PROVISIONING_IS_COMPOSED_HERE",
    )))
    return ClassicReceiptTimestampCompositionV1(
        receipt_sha256=hashlib.sha256(original_receipt_bytes).hexdigest(),
        receipt_attestation_payload_sha256=verified_receipt.signed_payload_sha256,
        receipt_issuer_id=verified_receipt.verified_issuer_id,
        receipt_key_id=verified_receipt.verified_key_id,
        receipt_claimed_signed_at_utc=_utc_claim(
            verified_receipt.receipt.attestation.signed_at_utc,
            "receipt attestation signed_at_utc",
        ),
        policy_envelope_sha256=policy.envelope_sha256,
        policy_sequence=policy.policy_sequence,
        timestamp_bundle=timestamp_result,
        receipt_existence_by_timestamp_status="NOT_PROVEN_RECEIPT_BYTES_NOT_IN_TIMESTAMPED_BUNDLE",
        provenance_status=provenance,
        status="RECEIPT_ATTESTATION_AND_NESTED_BUNDLE_TIMESTAMP_VERIFIED_NOT_AUTHENTICATED",
        remaining_blockers=blockers,
    )
