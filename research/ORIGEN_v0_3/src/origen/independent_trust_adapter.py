"""Fail-closed boundary for the not-yet-provisioned independent trust adapter.

No institutional trust roots, controlled artifact store, trusted-time service,
or independent ledger have been provisioned and independently reviewed for
this repository. Until those dependencies exist, every request returns the
single non-authenticating BLOCKED_PROVENANCE enum value.

Do not replace this gate with caller-supplied booleans, callbacks, key maps, or
reference sets. A future implementation must be separately reviewed and bind
original artifact bytes to independently controlled trust roots.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum

from .trust_policy_envelope_v1 import (
    MAX_POLICY_BYTES,
    VerifiedTrustPolicy,
    verify_receipt_attestation_with_verified_policy,
    verify_signed_trust_policy,
)
from .trust_receipt_v1 import MAX_TRUST_RECEIPT_BYTES
from .trust_verifier_v1 import CryptographicallyVerifiedReceipt


class ProvenanceStatus(str, Enum):
    """Only status this unprovisioned adapter is capable of returning."""

    BLOCKED_PROVENANCE = "BLOCKED_PROVENANCE"


INDEPENDENT_TRUST_BACKEND_NOT_PROVISIONED = (
    "INDEPENDENT_TRUST_BACKEND_NOT_PROVISIONED"
)

def _normalize_signed_policy_verification_time(value: object) -> datetime:
    """Sample an untrusted caller tzinfo once and freeze the instant as UTC."""
    if type(value) is not datetime or value.tzinfo is None:
        raise ValueError("verification_time must be an exact timezone-aware datetime")
    try:
        offset = value.utcoffset()
    except Exception as exc:
        raise ValueError("verification_time timezone offset is invalid") from exc
    if type(offset) is not timedelta:
        raise ValueError("verification_time timezone offset must be an exact timedelta")
    try:
        return (value.replace(tzinfo=None) - offset).replace(tzinfo=timezone.utc)
    except Exception as exc:
        raise ValueError("verification_time cannot be normalized to UTC") from exc



@dataclass(frozen=True, slots=True)
class IndependentProvenanceInspection:
    """Root-attestation inspection whose overall provenance verdict stays blocked."""

    root_attestation: CryptographicallyVerifiedReceipt
    provenance_status: ProvenanceStatus
    blocking_reason: str


def inspect_independent_provenance_with_policy(
    original_receipt_bytes: bytes,
    verified_policy: VerifiedTrustPolicy,
    *,
    pinned_root_public_key_bytes: bytes,
    expected_root_key_id: str,
    minimum_policy_sequence: int,
    verification_time: datetime,
) -> IndependentProvenanceInspection:
    """Verify the receipt's root attestation but keep full provenance fail-closed.

    This is a narrow integration seam for the signed-policy and receipt verifier.
    A successful root signature is only one layer: until nested signatures,
    RFC 3161 tokens, external ledger inclusion, original physical artifacts and
    independent custody are verified by provisioned services, the returned
    provenance status is always BLOCKED_PROVENANCE.
    """
    if type(original_receipt_bytes) is not bytes:
        raise TypeError("original_receipt_bytes must be exact bytes")
    if not original_receipt_bytes:
        raise ValueError("original_receipt_bytes must not be empty")
    if len(original_receipt_bytes) > MAX_TRUST_RECEIPT_BYTES:
        raise ValueError(
            f"original_receipt_bytes must not exceed {MAX_TRUST_RECEIPT_BYTES} bytes"
        )
    root_attestation = verify_receipt_attestation_with_verified_policy(
        original_receipt_bytes,
        verified_policy,
        pinned_root_public_key_bytes=pinned_root_public_key_bytes,
        expected_root_key_id=expected_root_key_id,
        minimum_policy_sequence=minimum_policy_sequence,
        verification_time=verification_time,
    )

    # Re-enter the public independent-provenance boundary only after the exact
    # receipt's root attestation has verified. The gate receives the same
    # immutable bytes object; any unexpected status or backend error is fatal.
    provenance_status = verify_independent_provenance(original_receipt_bytes)
    if (
        type(provenance_status) is not ProvenanceStatus
        or provenance_status is not ProvenanceStatus.BLOCKED_PROVENANCE
    ):
        raise RuntimeError(
            "independent provenance adapter violated its fail-closed contract"
        )

    return IndependentProvenanceInspection(
        root_attestation=root_attestation,
        provenance_status=provenance_status,
        blocking_reason=INDEPENDENT_TRUST_BACKEND_NOT_PROVISIONED,
    )



def inspect_independent_provenance_with_signed_policy(
    original_receipt_bytes: bytes,
    *,
    signed_policy_envelope_bytes: bytes,
    pinned_root_public_key_bytes: bytes,
    expected_root_key_id: str,
    minimum_policy_sequence: int,
    verification_time: datetime,
) -> IndependentProvenanceInspection:
    """Deployment-facing composition over exact signed policy-envelope bytes.

    Unlike the lower-level object-taking bridge, this entry point does not
    accept a caller-supplied VerifiedTrustPolicy. It verifies the exact policy
    envelope inside the call, then verifies the receipt under that result and
    keeps full provenance BLOCKED_PROVENANCE.

    Root pin, key ID, sequence floor and clock remain deployment/caller inputs;
    this function does not authenticate their provisioning or provide trusted
    time. It verifies only the root receipt attestation, not nested signatures,
    RFC 3161, ledger inclusion, physical truth or independent custody.
    """
    if type(signed_policy_envelope_bytes) is not bytes:
        raise TypeError("signed_policy_envelope_bytes must be exact bytes")
    if not signed_policy_envelope_bytes:
        raise ValueError("signed_policy_envelope_bytes must not be empty")
    if len(signed_policy_envelope_bytes) > MAX_POLICY_BYTES:
        raise ValueError(
            f"signed_policy_envelope_bytes must not exceed {MAX_POLICY_BYTES} bytes"
        )

    verification_time_utc = _normalize_signed_policy_verification_time(
        verification_time
    )
    verified_policy = verify_signed_trust_policy(
        signed_policy_envelope_bytes,
        pinned_root_public_key_bytes=pinned_root_public_key_bytes,
        expected_root_key_id=expected_root_key_id,
        minimum_policy_sequence=minimum_policy_sequence,
        verification_time=verification_time_utc,
    )
    return inspect_independent_provenance_with_policy(
        original_receipt_bytes,
        verified_policy,
        pinned_root_public_key_bytes=pinned_root_public_key_bytes,
        expected_root_key_id=expected_root_key_id,
        minimum_policy_sequence=minimum_policy_sequence,
        verification_time=verification_time_utc,
    )


def verify_independent_provenance(original_receipt_bytes: bytes) -> ProvenanceStatus:
    """Fail closed until independent trust infrastructure is deployed.

    The input limit is shared with the strict receipt parser so oversized
    documents cannot cross this public boundary if a backend is provisioned
    later. This function still does not parse claims, trust digests, inspect
    caller-provided references, or invoke caller-controlled verifiers.

    Its return type has no AUTHENTICATED member, so this module cannot issue
    an authenticated status.
    """
    if type(original_receipt_bytes) is not bytes:
        raise TypeError("original_receipt_bytes must be exact bytes")
    if not original_receipt_bytes:
        raise ValueError("original_receipt_bytes must not be empty")
    if len(original_receipt_bytes) > MAX_TRUST_RECEIPT_BYTES:
        raise ValueError(
            f"original_receipt_bytes must not exceed {MAX_TRUST_RECEIPT_BYTES} bytes"
        )
    return ProvenanceStatus.BLOCKED_PROVENANCE
