"""Synthetic adversarial tests for the deployment trust-provider contract."""
from __future__ import annotations

import base64
import secrets
import json
import hashlib
import inspect
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from enum import Enum
from unittest.mock import patch
from dataclasses import replace
from datetime import timedelta, timezone

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from origen.deployment_trust_provider_v1 import (
    CLASSIC_POLICY_DOMAIN,
    DeploymentTrustCommit,
    DeploymentTrustProvider,
    DeploymentTrustSnapshot,
    ExternalEvidenceAdvanceV1,
    ExternalEvidenceAdvanceV2,
    ExternalEvidenceAdvanceV3,
    ExternalEvidenceWatermarkV1,
    TrustProviderUnavailable,
    TrustStateOutcome,
    TrustStateRejected,
    _accepted_external_evidence_watermark_sha256,
    _clock_sample_sha256,
    _trust_configuration_sha256,
    _validated_external_evidence_watermark,
    _require_policy_and_receipt_inside_time_window,
    _time_window,
    _verify_clock_sample_attestation,
    verify_signed_trust_policy_v3,
    verify_receipt_attestation,
    inspect_receipt_with_deployment_trust_provider,
    _inspect_receipt_with_deployment_trust_provider_using_provider,
    _inspect_receipt_with_deployment_trust_provider_snapshot,
)
from origen.independent_trust_adapter import ProvenanceStatus, _verify_independent_provenance_with_explicit_context
from origen.timestamp_nonce_challenge_v1 import (
    TimestampNonceChallengeV1,
    timestamp_nonce_challenge_sha256 as compute_timestamp_nonce_challenge_sha256,
)
from test_receipt_policy_integration_v3 import (
    POLICY_SEQUENCE,
    ROOT_KEY_ID,
    signed_v3_policy,
)
from test_trust_verifier_v1 import NOW, signed_receipt


def _canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def signed_clock_sample(
    private_key,
    *,
    clock_source_id,
    clock_sample_id,
    key_id,
    trusted_time_utc,
    uncertainty_ms,
    valid_until_utc,
):
    document = {
        "schema": "origen.clock-sample-attestation.v1",
        "policy_domain": CLASSIC_POLICY_DOMAIN,
        "clock_source_id": clock_source_id,
        "clock_sample_id": clock_sample_id,
        "sampled_at_utc": trusted_time_utc.isoformat(
            timespec="microseconds"
        ).replace("+00:00", "Z"),
        "uncertainty_ms": uncertainty_ms,
        "valid_until_utc": valid_until_utc.isoformat(
            timespec="microseconds"
        ).replace("+00:00", "Z"),
        "key_id": key_id,
        "signature": {"algorithm": "ed25519", "signature_b64": ""},
    }
    unsigned = dict(document)
    unsigned.pop("signature")
    message = b"ORIGEN_CLOCK_SAMPLE_V1\x00" + _canonical(unsigned)
    document["signature"]["signature_b64"] = base64.b64encode(
        private_key.sign(message)
    ).decode("ascii")
    return _canonical(document)


class SyntheticTrustProvider:
    """Test-only CAS provider. It is not a deployment backend."""

    def __init__(self, snapshot):
        self.snapshot = snapshot
        self._commit_lock = threading.Lock()
        self.read_count = 0
        self.commit_count = 0
        self.last_commit_arguments = None
        self.last_commit_result = None
        self.race_before_commit = False
        self.fail_read = False
        self.fail_commit = False
        self.commit_time_utc = None
        self.pending_timestamp_nonce_challenge = None
        self.consumed_timestamp_nonce_challenge_ids = set()
        self.consumed_timestamp_nonce_values = set()

    def read_snapshot(self, *, policy_domain):
        self.read_count += 1
        if self.fail_read:
            raise OSError("synthetic provider outage")
        # Return the stored snapshot even when it is mis-scoped so the
        # application boundary, not this test double, must reject it.
        return self.snapshot

    def read_timestamp_nonce_challenge(
        self,
        *,
        policy_domain,
        expected_state_backend_id,
        expected_state_generation,
        expected_root_generation,
        expected_physical_trust_context_generation,
        expected_physical_trust_context_sha256,
    ):
        with self._commit_lock:
            challenge = self.pending_timestamp_nonce_challenge
            if challenge is None:
                raise OSError("no provider-issued timestamp nonce challenge is pending")
            if type(challenge) is not TimestampNonceChallengeV1:
                raise OSError("provider timestamp nonce challenge has an invalid exact type")
            if (
                policy_domain != self.snapshot.policy_domain
                or expected_state_backend_id != self.snapshot.state_backend_id
                or expected_state_generation != self.snapshot.state_generation
                or expected_root_generation != self.snapshot.root_generation
                or expected_physical_trust_context_generation
                != self.snapshot.physical_trust_context_generation
                or expected_physical_trust_context_sha256
                != self.snapshot.physical_trust_context_sha256
                or challenge.policy_domain != policy_domain
                or challenge.state_backend_id != expected_state_backend_id
                or challenge.state_generation != expected_state_generation
                or challenge.root_generation != expected_root_generation
                or challenge.physical_trust_context_generation
                != expected_physical_trust_context_generation
                or challenge.physical_trust_context_sha256
                != expected_physical_trust_context_sha256
            ):
                raise OSError("provider timestamp nonce challenge snapshot binding changed")
    
            current_time = self.commit_time_utc or self.snapshot.trusted_time_utc
            uncertainty_ms = self.snapshot.clock_uncertainty_ms
            if type(uncertainty_ms) is not int or uncertainty_ms < 0:
                raise OSError("provider timestamp nonce challenge clock uncertainty is invalid")
            try:
                earliest = self.snapshot.trusted_time_utc - timedelta(milliseconds=uncertainty_ms)
                latest = self.snapshot.trusted_time_utc + timedelta(milliseconds=uncertainty_ms)
            except OverflowError as exc:
                raise OSError("provider timestamp nonce challenge clock interval is invalid") from exc
            challenge_nonces = (
                challenge.policy_timestamp_nonce,
                challenge.custody_timestamp_nonce,
            )
            if challenge.nested_signature_bundle_timestamp_nonce is not None:
                challenge_nonces += (challenge.nested_signature_bundle_timestamp_nonce,)
            if challenge.receipt_timestamp_nonce is not None:
                challenge_nonces += (challenge.receipt_timestamp_nonce,)
            if (
                challenge.challenge_id in self.consumed_timestamp_nonce_challenge_ids
                or any(
                    nonce in self.consumed_timestamp_nonce_values
                    for nonce in challenge_nonces
                )
                or challenge.issued_at_utc > earliest
                or challenge.issued_at_utc > current_time
                or challenge.expires_at_utc > self.snapshot.clock_sample_valid_until_utc
                or latest >= challenge.expires_at_utc
                or current_time >= challenge.expires_at_utc
            ):
                raise OSError(
                    "provider timestamp nonce challenge is stale, expired, or already-consumed"
                )
            return challenge

    def issue_timestamp_nonce_challenge(
        self,
        *,
        expected_state_generation,
        expected_trust_configuration_sha256,
        expected_clock_sample_sha256,
        policy_domain,
        expected_state_backend_id,
        expected_root_generation,
        expected_physical_trust_context_generation,
        expected_physical_trust_context_sha256,
        earliest_trusted_time_utc,
        latest_trusted_time_utc,
        clock_sample_valid_until_utc,
        include_nested_signature_bundle_timestamp_nonce,
        include_receipt_timestamp_nonce=False,
    ):
        with self._commit_lock:
            snapshot = self.snapshot
            if (
                expected_state_generation != snapshot.state_generation
                or expected_trust_configuration_sha256 != _trust_configuration_sha256(snapshot)
                or expected_clock_sample_sha256 != _clock_sample_sha256(snapshot)
                or policy_domain != snapshot.policy_domain
                or expected_state_backend_id != snapshot.state_backend_id
                or expected_root_generation != snapshot.root_generation
                or expected_physical_trust_context_generation
                != snapshot.physical_trust_context_generation
                or expected_physical_trust_context_sha256
                != snapshot.physical_trust_context_sha256
                or clock_sample_valid_until_utc != snapshot.clock_sample_valid_until_utc
            ):
                raise OSError("challenge issuance snapshot changed")
            if type(include_nested_signature_bundle_timestamp_nonce) is not bool:
                raise OSError("nested nonce request flag must be an exact boolean")
            if type(include_receipt_timestamp_nonce) is not bool:
                raise OSError("receipt nonce request flag must be an exact boolean")
            if include_receipt_timestamp_nonce and not include_nested_signature_bundle_timestamp_nonce:
                raise OSError("receipt nonce requires the nested-bundle nonce")
            if self.pending_timestamp_nonce_challenge is not None:
                raise OSError("a timestamp nonce challenge is already pending")
            if (
                type(earliest_trusted_time_utc) is not type(snapshot.trusted_time_utc)
                or type(latest_trusted_time_utc) is not type(snapshot.trusted_time_utc)
                or earliest_trusted_time_utc > latest_trusted_time_utc
                or latest_trusted_time_utc >= clock_sample_valid_until_utc
            ):
                raise OSError("challenge issuance clock interval is invalid")

            nonces = set()
            required_nonce_count = (
                2
                + int(include_nested_signature_bundle_timestamp_nonce)
                + int(include_receipt_timestamp_nonce)
            )
            while len(nonces) < required_nonce_count:
                nonces.add(secrets.randbelow((1 << 63) - 1) + 1)
            values = iter(sorted(nonces))
            issued = TimestampNonceChallengeV1(
                challenge_id="synthetic-issued-" + secrets.token_hex(12),
                policy_domain=policy_domain,
                state_backend_id=expected_state_backend_id,
                policy_timestamp_nonce=next(values),
                custody_timestamp_nonce=next(values),
                state_generation=expected_state_generation,
                root_generation=expected_root_generation,
                physical_trust_context_generation=expected_physical_trust_context_generation,
                physical_trust_context_sha256=expected_physical_trust_context_sha256,
                issued_at_utc=earliest_trusted_time_utc,
                expires_at_utc=min(
                    latest_trusted_time_utc + timedelta(seconds=10),
                    clock_sample_valid_until_utc,
                ),
                nested_signature_bundle_timestamp_nonce=(
                    next(values) if include_nested_signature_bundle_timestamp_nonce else None
                ),
                receipt_timestamp_nonce=(
                    next(values) if include_receipt_timestamp_nonce else None
                ),
            )
            self.pending_timestamp_nonce_challenge = issued
            return issued

    def _consume_timestamp_nonce_challenge(self, challenge_id, *, consume_nested=False, consume_receipt=False):
        challenge = self.pending_timestamp_nonce_challenge
        self.consumed_timestamp_nonce_challenge_ids.add(challenge_id)
        self.consumed_timestamp_nonce_values.add(challenge.policy_timestamp_nonce)
        self.consumed_timestamp_nonce_values.add(challenge.custody_timestamp_nonce)
        if consume_nested and challenge.nested_signature_bundle_timestamp_nonce is not None:
            self.consumed_timestamp_nonce_values.add(
                challenge.nested_signature_bundle_timestamp_nonce
            )
        if consume_receipt and challenge.receipt_timestamp_nonce is not None:
            self.consumed_timestamp_nonce_values.add(challenge.receipt_timestamp_nonce)

    def _before_atomic_commit(self):
        """No-op seam for deterministic concurrency tests."""
        return None

    def compare_and_advance(self, **kwargs):
        # This observation only synchronizes contenders; it never authorizes
        # a commit. The authoritative generation comparison and all mutations
        # happen together under the provider lock below.
        if kwargs.get("expected_state_generation") == self.snapshot.state_generation:
            self._before_atomic_commit()
        with self._commit_lock:
            result = self._compare_and_advance_locked(**kwargs)
            self.last_commit_result = result
            return result

    def _compare_and_advance_locked(
        self,
        *,
        expected_state_generation,
        expected_trust_configuration_sha256,
        expected_clock_sample_sha256,
        policy_domain,
        root_key_id,
        root_generation,
        policy_sequence,
        policy_envelope_sha256,
        raw_policy_envelope_bytes,
        raw_receipt_bytes,
        expected_external_evidence_watermark_sha256,
        external_evidence_advance=None,
        timestamp_nonce_challenge_id=None,
        timestamp_nonce_challenge_sha256=None,
    ):
        self.commit_count += 1
        self.last_commit_arguments = {
            "expected_state_generation": expected_state_generation,
            "expected_trust_configuration_sha256": expected_trust_configuration_sha256,
            "expected_clock_sample_sha256": expected_clock_sample_sha256,
            "policy_domain": policy_domain,
            "root_key_id": root_key_id,
            "root_generation": root_generation,
            "policy_sequence": policy_sequence,
            "policy_envelope_sha256": policy_envelope_sha256,
            "raw_policy_envelope_bytes": raw_policy_envelope_bytes,
            "raw_receipt_bytes": raw_receipt_bytes,
            "expected_external_evidence_watermark_sha256": expected_external_evidence_watermark_sha256,
            "external_evidence_advance": external_evidence_advance,
            "timestamp_nonce_challenge_id": timestamp_nonce_challenge_id,
            "timestamp_nonce_challenge_sha256": timestamp_nonce_challenge_sha256,
        }
        if self.fail_commit:
            raise OSError("synthetic durable commit failure")
        if self.race_before_commit:
            self.snapshot = replace(
                self.snapshot,
                state_generation=self.snapshot.state_generation + 1,
            )
        if expected_state_generation != self.snapshot.state_generation:
            return DeploymentTrustCommit(
                TrustStateOutcome.CONFLICT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        try:
            _verify_clock_sample_attestation(self.snapshot)
        except (TypeError, ValueError):
            return DeploymentTrustCommit(
                TrustStateOutcome.CONFLICT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        if expected_clock_sample_sha256 != _clock_sample_sha256(self.snapshot):
            return DeploymentTrustCommit(
                TrustStateOutcome.CONFLICT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        # The CAS independently verifies the exact immutable signed bytes
        # under the same lock before any nonce or trust-state mutation.
        try:
            if (
                type(raw_policy_envelope_bytes) is not bytes
                or type(raw_receipt_bytes) is not bytes
            ):
                raise ValueError("CAS evidence must be exact bytes")
            if hashlib.sha256(raw_policy_envelope_bytes).hexdigest() != policy_envelope_sha256:
                raise ValueError("policy digest does not match exact CAS bytes")
            verified_policy = verify_signed_trust_policy_v3(
                raw_policy_envelope_bytes,
                pinned_root_public_key_bytes=self.snapshot.root_public_key_bytes,
                expected_root_key_id=self.snapshot.root_key_id,
                expected_policy_domain=CLASSIC_POLICY_DOMAIN,
                minimum_policy_sequence=self.snapshot.minimum_policy_sequence,
                verification_time=self.snapshot.trusted_time_utc,
            )
            verified_receipt = verify_receipt_attestation(
                raw_receipt_bytes,
                verified_policy.policy,
                verification_time=self.snapshot.trusted_time_utc,
            )
            earliest, latest = _time_window(self.snapshot)
            _require_policy_and_receipt_inside_time_window(
                verified_policy,
                verified_receipt,
                earliest=earliest,
                latest=latest,
            )
            receipt_digest = hashlib.sha256(raw_receipt_bytes).hexdigest()
            if (
                verified_policy.policy_sequence != policy_sequence
                or verified_policy.envelope_sha256 != policy_envelope_sha256
                or verified_receipt.receipt.raw_sha256 != receipt_digest
            ):
                raise ValueError("CAS policy/receipt bytes do not match the proposed state")
            if external_evidence_advance is not None and (
                external_evidence_advance.raw_policy_envelope_bytes
                != raw_policy_envelope_bytes
                or external_evidence_advance.raw_receipt_bytes != raw_receipt_bytes
            ):
                raise ValueError("external-evidence CAS bytes differ from the exact policy/receipt")
        except Exception:
            return DeploymentTrustCommit(
                TrustStateOutcome.CONFLICT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        if (
            self.commit_time_utc is not None
            and self.commit_time_utc > self.snapshot.clock_sample_valid_until_utc
        ):
            return DeploymentTrustCommit(
                TrustStateOutcome.CONFLICT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        if expected_trust_configuration_sha256 != _trust_configuration_sha256(self.snapshot):
            return DeploymentTrustCommit(
                TrustStateOutcome.CONFLICT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        if (timestamp_nonce_challenge_id is None) != (timestamp_nonce_challenge_sha256 is None):
            return DeploymentTrustCommit(
                TrustStateOutcome.CONFLICT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        if (
            type(external_evidence_advance) in (ExternalEvidenceAdvanceV2, ExternalEvidenceAdvanceV3)
            and timestamp_nonce_challenge_id is None
        ):
            return DeploymentTrustCommit(
                TrustStateOutcome.CONFLICT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        if timestamp_nonce_challenge_id is not None:
            challenge = self.pending_timestamp_nonce_challenge
            if (
                challenge is None
                or challenge.challenge_id != timestamp_nonce_challenge_id
                or compute_timestamp_nonce_challenge_sha256(challenge) != timestamp_nonce_challenge_sha256
                or challenge.policy_domain != self.snapshot.policy_domain
                or challenge.state_backend_id != self.snapshot.state_backend_id
                or challenge.challenge_id in self.consumed_timestamp_nonce_challenge_ids
                or challenge.policy_timestamp_nonce in self.consumed_timestamp_nonce_values
                or challenge.custody_timestamp_nonce in self.consumed_timestamp_nonce_values
                or (
                    type(external_evidence_advance) in (ExternalEvidenceAdvanceV2, ExternalEvidenceAdvanceV3)
                    and (
                        challenge.nested_signature_bundle_timestamp_nonce is None
                        or challenge.nested_signature_bundle_timestamp_nonce
                        != external_evidence_advance.nested_signature_bundle_timestamp_nonce
                        or challenge.nested_signature_bundle_timestamp_nonce
                        in self.consumed_timestamp_nonce_values
                    )
                )
                or (
                    type(external_evidence_advance) is ExternalEvidenceAdvanceV3
                    and (
                        challenge.receipt_timestamp_nonce is None
                        or challenge.receipt_timestamp_nonce != external_evidence_advance.receipt_timestamp_nonce
                        or challenge.receipt_timestamp_nonce in self.consumed_timestamp_nonce_values
                    )
                )
                or (
                    type(external_evidence_advance) is not ExternalEvidenceAdvanceV3
                    and challenge.receipt_timestamp_nonce is not None
                )
                or challenge.state_generation != expected_state_generation
                or challenge.state_generation != self.snapshot.state_generation
                or challenge.root_generation != self.snapshot.root_generation
                or challenge.physical_trust_context_generation != self.snapshot.physical_trust_context_generation
                or challenge.physical_trust_context_sha256 != self.snapshot.physical_trust_context_sha256
                or challenge.issued_at_utc
                > self.snapshot.trusted_time_utc
                - timedelta(milliseconds=self.snapshot.clock_uncertainty_ms)
                or challenge.expires_at_utc > self.snapshot.clock_sample_valid_until_utc
                or self.snapshot.trusted_time_utc
                + timedelta(milliseconds=self.snapshot.clock_uncertainty_ms)
                >= challenge.expires_at_utc
                or (self.commit_time_utc or self.snapshot.trusted_time_utc)
                >= challenge.expires_at_utc
            ):
                return DeploymentTrustCommit(
                    TrustStateOutcome.CONFLICT,
                    self.snapshot.state_generation,
                    policy_sequence,
                    policy_envelope_sha256,
                    self.snapshot.trusted_time_latest_utc,
                )
        if policy_domain != self.snapshot.policy_domain:
            return DeploymentTrustCommit(
                TrustStateOutcome.CONFLICT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        if root_key_id != self.snapshot.root_key_id or root_generation != self.snapshot.root_generation:
            return DeploymentTrustCommit(
                TrustStateOutcome.CONFLICT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        if policy_sequence < self.snapshot.accepted_policy_sequence:
            return DeploymentTrustCommit(
                TrustStateOutcome.ROLLBACK,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )
        if (
            policy_sequence == self.snapshot.accepted_policy_sequence
            and policy_envelope_sha256 != self.snapshot.accepted_policy_envelope_sha256
        ):
            return DeploymentTrustCommit(
                TrustStateOutcome.EQUIVOCATION,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )

        candidate_earliest = self.snapshot.trusted_time_utc - timedelta(
            milliseconds=self.snapshot.clock_uncertainty_ms
        )
        candidate_latest = self.snapshot.trusted_time_utc + timedelta(
            milliseconds=self.snapshot.clock_uncertainty_ms
        )
        if (
            self.snapshot.trusted_time_latest_utc is not None
            and candidate_earliest < self.snapshot.trusted_time_latest_utc
        ):
            return DeploymentTrustCommit(
                TrustStateOutcome.TIME_ROLLBACK,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
            )

        next_watermark = _validated_external_evidence_watermark(
            self.snapshot,
            expected_external_evidence_watermark_sha256,
            external_evidence_advance,
        )
        policy_advanced = policy_sequence > self.snapshot.accepted_policy_sequence
        time_advanced = (
            self.snapshot.trusted_time_latest_utc is None
            or candidate_latest > self.snapshot.trusted_time_latest_utc
        )
        evidence_advanced = next_watermark != self.snapshot.accepted_external_evidence_watermark

        if timestamp_nonce_challenge_id is not None:
            self._consume_timestamp_nonce_challenge(
                timestamp_nonce_challenge_id,
                consume_nested=type(external_evidence_advance) in (ExternalEvidenceAdvanceV2, ExternalEvidenceAdvanceV3),
                consume_receipt=type(external_evidence_advance) is ExternalEvidenceAdvanceV3,
            )

        if not (policy_advanced or time_advanced or evidence_advanced):
            return DeploymentTrustCommit(
                TrustStateOutcome.IDEMPOTENT,
                self.snapshot.state_generation,
                policy_sequence,
                policy_envelope_sha256,
                self.snapshot.trusted_time_latest_utc,
                _accepted_external_evidence_watermark_sha256(next_watermark),
                receipt_digest,
            )

        if policy_advanced:
            outcome = TrustStateOutcome.ADVANCED
        elif evidence_advanced and time_advanced:
            outcome = TrustStateOutcome.TIME_AND_EVIDENCE_ADVANCED
        elif evidence_advanced:
            outcome = TrustStateOutcome.EVIDENCE_ADVANCED
        else:
            outcome = TrustStateOutcome.TIME_ADVANCED

        next_generation = self.snapshot.state_generation + 1
        self.snapshot = replace(
            self.snapshot,
            state_generation=next_generation,
            accepted_policy_sequence=policy_sequence if policy_advanced else self.snapshot.accepted_policy_sequence,
            accepted_policy_envelope_sha256=policy_envelope_sha256 if policy_advanced else self.snapshot.accepted_policy_envelope_sha256,
            trusted_time_latest_utc=candidate_latest if time_advanced else self.snapshot.trusted_time_latest_utc,
            accepted_external_evidence_watermark=next_watermark,
        )
        return DeploymentTrustCommit(
            outcome,
            next_generation,
            policy_sequence,
            policy_envelope_sha256,
            self.snapshot.trusted_time_latest_utc,
            _accepted_external_evidence_watermark_sha256(next_watermark),
            receipt_digest,
        )


class TestDeploymentTrustProviderV1(unittest.TestCase):
    def setUp(self):
        self.receipt_bytes, self.receipt_public_key, _ = signed_receipt()
        self.clock_private_key = Ed25519PrivateKey.generate()
        self.clock_public_key_bytes = self.clock_private_key.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        self.clock_sample_key_id = "synthetic-clock-key-1"
        self.clock_sample_id = "synthetic-clock-sample-0001"
        clock_authorization = self.clock_policy_key_entry()
        self.policy_bytes, self.root_public_key = signed_v3_policy(
            self.receipt_public_key,
            additional_issuer_keys=(clock_authorization,),
        )
        self.clock_sample_valid_until_utc = NOW + timedelta(seconds=60)
        self.clock_sample_envelope_bytes = signed_clock_sample(
            self.clock_private_key,
            clock_source_id="synthetic-clock",
            clock_sample_id=self.clock_sample_id,
            key_id=self.clock_sample_key_id,
            trusted_time_utc=NOW,
            uncertainty_ms=0,
            valid_until_utc=self.clock_sample_valid_until_utc,
        )
        self.snapshot = DeploymentTrustSnapshot(
            policy_domain=CLASSIC_POLICY_DOMAIN,
            root_public_key_bytes=self.root_public_key,
            root_key_id=ROOT_KEY_ID,
            root_generation=1,
            minimum_policy_sequence=POLICY_SEQUENCE - 1,
            state_generation=7,
            accepted_policy_sequence=POLICY_SEQUENCE - 1,
            accepted_policy_envelope_sha256="a" * 64,
            trusted_time_latest_utc=NOW - timedelta(seconds=1),
            trusted_time_utc=NOW,
            clock_uncertainty_ms=0,
            maximum_clock_uncertainty_ms=100,
            clock_source_id="synthetic-clock",
            clock_sample_key_id=self.clock_sample_key_id,
            clock_sample_public_key_bytes=self.clock_public_key_bytes,
            clock_sample_envelope_bytes=self.clock_sample_envelope_bytes,
            clock_sample_id=self.clock_sample_id,
            clock_sample_valid_until_utc=NOW + timedelta(seconds=60),
            maximum_clock_sample_age_ms=120_000,
            state_backend_id="synthetic-cas-store",
            provisioning_record_sha256="b" * 64,
        )
        self.provider = SyntheticTrustProvider(self.snapshot)

    def with_signed_sample(self, snapshot, **changes):
        candidate = replace(snapshot, **changes)
        envelope = signed_clock_sample(
            self.clock_private_key,
            clock_source_id=candidate.clock_source_id,
            clock_sample_id=candidate.clock_sample_id,
            key_id=candidate.clock_sample_key_id,
            trusted_time_utc=candidate.trusted_time_utc,
            uncertainty_ms=candidate.clock_uncertainty_ms,
            valid_until_utc=candidate.clock_sample_valid_until_utc,
        )
        return replace(candidate, clock_sample_envelope_bytes=envelope)

    def clock_policy_key_entry(self, *, revoked=False, role="TRUSTED_TIME_AUTHORITY"):
        return {
            "issuer_id": "synthetic-clock",
            "key_id": self.clock_sample_key_id,
            "public_key_b64": base64.b64encode(self.clock_public_key_bytes).decode("ascii"),
            "valid_from_utc": "2026-01-01T00:00:00Z",
            "valid_until_utc": "2027-01-01T00:00:00Z",
            "revoked": revoked,
            "authorizations": [
                {"role": role, "artifact_types": ["CLOCK_SAMPLE"]}
            ],
        }

    def inspect(self, **overrides):
        args = {
            "original_receipt_bytes": self.receipt_bytes,
            "signed_policy_envelope_bytes": self.policy_bytes,
            "provider": self.provider,
        }
        args.update(overrides)
        return _inspect_receipt_with_deployment_trust_provider_using_provider(**args)

    def test_public_nonce_challenge_issuance_fails_closed_without_bootstrap_provider(self):
        from origen import deployment_trust_provider_v1 as provider_module

        issue = getattr(provider_module, "issue_timestamp_nonce_challenge", None)
        self.assertTrue(callable(issue), "public nonce-challenge issuance API is missing")
        with patch(
            "origen.deployment_trust_provider_bootstrap._load_deployment_trust_provider",
            return_value=None,
        ):
            with self.assertRaisesRegex(
                TrustProviderUnavailable,
                "not out-of-band provisioned",
            ):
                issue()

    def test_public_nonce_challenge_issuance_uses_signed_snapshot_and_persists_without_cas(self):
        from origen import deployment_trust_provider_v1 as provider_module

        issue = getattr(provider_module, "issue_timestamp_nonce_challenge", None)
        self.assertTrue(callable(issue), "public nonce-challenge issuance API is missing")
        base = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            clock_uncertainty_ms=10,
        )
        snapshot = self.with_signed_sample(base)
        self.provider.snapshot = snapshot

        with patch(
            "origen.deployment_trust_provider_bootstrap._load_deployment_trust_provider",
            return_value=self.provider,
        ):
            challenge = issue(
                include_nested_signature_bundle_timestamp_nonce=True
            )

        earliest = snapshot.trusted_time_utc - timedelta(milliseconds=10)
        latest = snapshot.trusted_time_utc + timedelta(milliseconds=10)
        self.assertEqual(challenge, self.provider.pending_timestamp_nonce_challenge)
        self.assertEqual(challenge.policy_domain, snapshot.policy_domain)
        self.assertEqual(challenge.state_backend_id, snapshot.state_backend_id)
        self.assertEqual(challenge.state_generation, snapshot.state_generation)
        self.assertEqual(challenge.root_generation, snapshot.root_generation)
        self.assertEqual(
            challenge.physical_trust_context_generation,
            snapshot.physical_trust_context_generation,
        )
        self.assertEqual(
            challenge.physical_trust_context_sha256,
            snapshot.physical_trust_context_sha256,
        )
        self.assertLessEqual(challenge.issued_at_utc, earliest)
        self.assertLess(latest, challenge.expires_at_utc)
        self.assertLessEqual(
            challenge.expires_at_utc,
            snapshot.clock_sample_valid_until_utc,
        )
        self.assertIsNotNone(
            challenge.nested_signature_bundle_timestamp_nonce
        )
        self.assertEqual(
            len({
                challenge.policy_timestamp_nonce,
                challenge.custody_timestamp_nonce,
                challenge.nested_signature_bundle_timestamp_nonce,
            }),
            3,
        )
        digest = compute_timestamp_nonce_challenge_sha256(challenge)
        self.assertEqual(len(digest), 64)
        self.assertEqual(self.provider.commit_count, 0)
        self.assertEqual(self.provider.snapshot.state_generation, snapshot.state_generation)
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(self.provider.consumed_timestamp_nonce_values, set())

    def test_public_nonce_challenge_issuance_rejects_provider_without_issue_method(self):
        from origen import deployment_trust_provider_v1 as provider_module

        issue = getattr(provider_module, "issue_timestamp_nonce_challenge", None)
        self.assertTrue(callable(issue), "public nonce-challenge issuance API is missing")
        read_only_provider = type(
            "ReadOnlyProvider",
            (),
            {"read_snapshot": self.provider.read_snapshot},
        )()
        with patch(
            "origen.deployment_trust_provider_bootstrap._load_deployment_trust_provider",
            return_value=read_only_provider,
        ):
            with self.assertRaisesRegex(
                TrustProviderUnavailable,
                "issue_timestamp_nonce_challenge",
            ):
                issue()
        self.assertEqual(self.provider.commit_count, 0)
        self.assertIsNone(self.provider.pending_timestamp_nonce_challenge)

    def test_v2_external_evidence_advance_requires_provider_nonce_challenge_before_cas(self):
        self.snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.provider.snapshot = self.snapshot
        advance = object.__new__(ExternalEvidenceAdvanceV2)
        object.__setattr__(advance, "raw_receipt_bytes", self.receipt_bytes)
        object.__setattr__(advance, "raw_policy_envelope_bytes", self.policy_bytes)
        object.__setattr__(advance, "nested_signature_bundle_timestamp_nonce", 303)
        commit_calls = []

        def commit_without_nonce_challenge(**kwargs):
            commit_calls.append(kwargs)
            return DeploymentTrustCommit(
                TrustStateOutcome.ADVANCED,
                self.snapshot.state_generation + 1,
                POLICY_SEQUENCE,
                hashlib.sha256(self.policy_bytes).hexdigest(),
                NOW,
                _accepted_external_evidence_watermark_sha256(None),
            )

        self.provider.compare_and_advance = commit_without_nonce_challenge
        with (
            patch(
                "origen.deployment_trust_provider_v1._external_evidence_advance_copy",
                return_value=advance,
            ),
            patch(
                "origen.deployment_trust_provider_v1._validated_external_evidence_watermark",
                return_value=None,
            ),
            self.assertRaisesRegex(
                TrustProviderUnavailable,
                "V2 external evidence advance requires a provider-issued timestamp nonce challenge",
            ),
        ):
            _inspect_receipt_with_deployment_trust_provider_snapshot(
                self.receipt_bytes,
                self.policy_bytes,
                provider=self.provider,
                provider_snapshot=self.snapshot,
                external_evidence_advance=advance,
            )

        self.assertEqual(commit_calls, [])
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(self.provider.consumed_timestamp_nonce_values, set())

    def test_v2_application_rejects_nested_nonce_mismatch_before_cas(self):
        self.snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.provider.snapshot = self.snapshot
        challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-v2-nonce-challenge-app-mismatch",
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            policy_timestamp_nonce=201,
            custody_timestamp_nonce=202,
            nested_signature_bundle_timestamp_nonce=203,
            state_generation=self.snapshot.state_generation,
            root_generation=self.snapshot.root_generation,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            issued_at_utc=NOW - timedelta(seconds=1),
            expires_at_utc=NOW + timedelta(seconds=10),
        )
        self.provider.pending_timestamp_nonce_challenge = challenge
        advance = object.__new__(ExternalEvidenceAdvanceV2)
        object.__setattr__(advance, "raw_receipt_bytes", self.receipt_bytes)
        object.__setattr__(advance, "raw_policy_envelope_bytes", self.policy_bytes)
        object.__setattr__(advance, "nested_signature_bundle_timestamp_nonce", 204)

        with (
            patch(
                "origen.deployment_trust_provider_v1._external_evidence_advance_copy",
                return_value=advance,
            ),
            patch(
                "origen.deployment_trust_provider_v1._validated_external_evidence_watermark",
                return_value=None,
            ),
            self.assertRaisesRegex(
                ValueError,
                "V2 nested signature bundle timestamp nonce or provider challenge binding is invalid",
            ),
        ):
            _inspect_receipt_with_deployment_trust_provider_snapshot(
                self.receipt_bytes,
                self.policy_bytes,
                provider=self.provider,
                provider_snapshot=self.snapshot,
                external_evidence_advance=advance,
            )

        self.assertEqual(self.provider.commit_count, 0)
        self.assertEqual(self.provider.snapshot.state_generation, 7)
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(self.provider.consumed_timestamp_nonce_values, set())

    def test_synthetic_provider_rejects_v2_nested_nonce_not_bound_to_challenge(self):
        self.snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.provider.snapshot = self.snapshot
        challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-v2-nonce-challenge-1",
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            policy_timestamp_nonce=101,
            custody_timestamp_nonce=102,
            nested_signature_bundle_timestamp_nonce=103,
            state_generation=self.snapshot.state_generation,
            root_generation=self.snapshot.root_generation,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            issued_at_utc=NOW - timedelta(seconds=1),
            expires_at_utc=NOW + timedelta(seconds=10),
        )
        self.provider.pending_timestamp_nonce_challenge = challenge
        advance = object.__new__(ExternalEvidenceAdvanceV2)
        object.__setattr__(advance, "raw_policy_envelope_bytes", self.policy_bytes)
        object.__setattr__(advance, "raw_receipt_bytes", self.receipt_bytes)
        object.__setattr__(advance, "nested_signature_bundle_timestamp_nonce", 104)
        next_watermark = ExternalEvidenceWatermarkV1(
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            log_id="synthetic-log",
            log_key_id="synthetic-log-key",
            log_public_key_sha256="a" * 64,
            ledger_tree_size=1,
            ledger_root_sha256="b" * 64,
            ledger_checkpoint_sha256="c" * 64,
            registry_id="synthetic-registry",
            registry_root_key_id="synthetic-registry-root",
            registry_root_public_key_sha256="d" * 64,
            registry_sequence=1,
            registry_sha256="e" * 64,
        )

        with patch(
            f"{__name__}._validated_external_evidence_watermark",
            return_value=next_watermark,
        ):
            result = self.provider.compare_and_advance(
                expected_state_generation=self.snapshot.state_generation,
                expected_trust_configuration_sha256=_trust_configuration_sha256(self.snapshot),
                expected_clock_sample_sha256=_clock_sample_sha256(self.snapshot),
                policy_domain=CLASSIC_POLICY_DOMAIN,
                root_key_id=self.snapshot.root_key_id,
                root_generation=self.snapshot.root_generation,
                policy_sequence=POLICY_SEQUENCE,
                policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
                raw_policy_envelope_bytes=self.policy_bytes,
                raw_receipt_bytes=self.receipt_bytes,
                expected_external_evidence_watermark_sha256=(
                    _accepted_external_evidence_watermark_sha256(None)
                ),
                external_evidence_advance=advance,
                timestamp_nonce_challenge_id=challenge.challenge_id,
                timestamp_nonce_challenge_sha256=compute_timestamp_nonce_challenge_sha256(
                    challenge
                ),
            )

        self.assertIs(result.outcome, TrustStateOutcome.CONFLICT)
        self.assertEqual(self.provider.snapshot.state_generation, 7)
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(self.provider.consumed_timestamp_nonce_values, set())

    def test_synthetic_provider_consumes_matching_v2_nested_nonce_atomically(self):
        self.snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.provider.snapshot = self.snapshot
        challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-v2-nonce-challenge-2",
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            policy_timestamp_nonce=111,
            custody_timestamp_nonce=112,
            nested_signature_bundle_timestamp_nonce=113,
            state_generation=self.snapshot.state_generation,
            root_generation=self.snapshot.root_generation,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            issued_at_utc=NOW - timedelta(seconds=1),
            expires_at_utc=NOW + timedelta(seconds=10),
        )
        self.provider.pending_timestamp_nonce_challenge = challenge
        advance = object.__new__(ExternalEvidenceAdvanceV2)
        object.__setattr__(advance, "raw_policy_envelope_bytes", self.policy_bytes)
        object.__setattr__(advance, "raw_receipt_bytes", self.receipt_bytes)
        object.__setattr__(advance, "nested_signature_bundle_timestamp_nonce", 113)
        next_watermark = ExternalEvidenceWatermarkV1(
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            log_id="synthetic-log",
            log_key_id="synthetic-log-key",
            log_public_key_sha256="a" * 64,
            ledger_tree_size=1,
            ledger_root_sha256="b" * 64,
            ledger_checkpoint_sha256="c" * 64,
            registry_id="synthetic-registry",
            registry_root_key_id="synthetic-registry-root",
            registry_root_public_key_sha256="d" * 64,
            registry_sequence=1,
            registry_sha256="e" * 64,
        )

        with patch(
            f"{__name__}._validated_external_evidence_watermark",
            return_value=next_watermark,
        ):
            result = self.provider.compare_and_advance(
                expected_state_generation=self.snapshot.state_generation,
                expected_trust_configuration_sha256=_trust_configuration_sha256(self.snapshot),
                expected_clock_sample_sha256=_clock_sample_sha256(self.snapshot),
                policy_domain=CLASSIC_POLICY_DOMAIN,
                root_key_id=self.snapshot.root_key_id,
                root_generation=self.snapshot.root_generation,
                policy_sequence=POLICY_SEQUENCE,
                policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
                raw_policy_envelope_bytes=self.policy_bytes,
                raw_receipt_bytes=self.receipt_bytes,
                expected_external_evidence_watermark_sha256=(
                    _accepted_external_evidence_watermark_sha256(None)
                ),
                external_evidence_advance=advance,
                timestamp_nonce_challenge_id=challenge.challenge_id,
                timestamp_nonce_challenge_sha256=compute_timestamp_nonce_challenge_sha256(
                    challenge
                ),
            )

        self.assertIs(result.outcome, TrustStateOutcome.ADVANCED)
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, {challenge.challenge_id})
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_values,
            {111, 112, 113},
        )

    def test_v1_policy_commit_keeps_two_nonce_consumption_with_optional_third(self):
        self.snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.provider.snapshot = self.snapshot
        challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-v1-two-nonce-compatibility",
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            policy_timestamp_nonce=301,
            custody_timestamp_nonce=302,
            nested_signature_bundle_timestamp_nonce=303,
            state_generation=self.snapshot.state_generation,
            root_generation=self.snapshot.root_generation,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            issued_at_utc=NOW - timedelta(seconds=1),
            expires_at_utc=NOW + timedelta(seconds=10),
        )
        self.provider.pending_timestamp_nonce_challenge = challenge

        result = self.provider.compare_and_advance(
            expected_state_generation=self.snapshot.state_generation,
            expected_trust_configuration_sha256=_trust_configuration_sha256(self.snapshot),
            expected_clock_sample_sha256=_clock_sample_sha256(self.snapshot),
            policy_domain=CLASSIC_POLICY_DOMAIN,
            root_key_id=self.snapshot.root_key_id,
            root_generation=self.snapshot.root_generation,
            policy_sequence=POLICY_SEQUENCE,
            policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
            raw_policy_envelope_bytes=self.policy_bytes,
            raw_receipt_bytes=self.receipt_bytes,
            expected_external_evidence_watermark_sha256=(
                _accepted_external_evidence_watermark_sha256(None)
            ),
            timestamp_nonce_challenge_id=challenge.challenge_id,
            timestamp_nonce_challenge_sha256=compute_timestamp_nonce_challenge_sha256(
                challenge
            ),
        )

        self.assertIs(result.outcome, TrustStateOutcome.ADVANCED)
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_values,
            {301, 302},
        )

    def test_idempotent_commit_consumes_nonce_challenge_without_advancing_snapshot_generation(self):
        self.snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            minimum_policy_sequence=POLICY_SEQUENCE - 1,
            accepted_policy_sequence=POLICY_SEQUENCE,
            accepted_policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
            trusted_time_latest_utc=NOW,
        )
        self.provider.snapshot = self.snapshot
        challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-idempotent-one-use-challenge",
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            policy_timestamp_nonce=401,
            custody_timestamp_nonce=402,
            nested_signature_bundle_timestamp_nonce=403,
            state_generation=self.snapshot.state_generation,
            root_generation=self.snapshot.root_generation,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            issued_at_utc=NOW - timedelta(seconds=1),
            expires_at_utc=NOW + timedelta(seconds=10),
        )
        self.provider.pending_timestamp_nonce_challenge = challenge

        def commit_challenge():
            return self.provider.compare_and_advance(
                expected_state_generation=self.snapshot.state_generation,
                expected_trust_configuration_sha256=_trust_configuration_sha256(self.snapshot),
                expected_clock_sample_sha256=_clock_sample_sha256(self.snapshot),
                policy_domain=CLASSIC_POLICY_DOMAIN,
                root_key_id=self.snapshot.root_key_id,
                root_generation=self.snapshot.root_generation,
                policy_sequence=POLICY_SEQUENCE,
                policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
                raw_policy_envelope_bytes=self.policy_bytes,
                raw_receipt_bytes=self.receipt_bytes,
                expected_external_evidence_watermark_sha256=(
                    _accepted_external_evidence_watermark_sha256(None)
                ),
                timestamp_nonce_challenge_id=challenge.challenge_id,
                timestamp_nonce_challenge_sha256=compute_timestamp_nonce_challenge_sha256(
                    challenge
                ),
            )

        first = commit_challenge()
        self.assertIs(first.outcome, TrustStateOutcome.IDEMPOTENT)
        self.assertEqual(first.state_generation, self.snapshot.state_generation)
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_challenge_ids,
            {challenge.challenge_id},
        )
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_values,
            {401, 402},
        )

        with self.assertRaisesRegex(
            OSError, "stale, expired, or already-consumed"
        ):
            self.provider.read_timestamp_nonce_challenge(
                policy_domain=CLASSIC_POLICY_DOMAIN,
                expected_state_backend_id=self.snapshot.state_backend_id,
                expected_state_generation=self.snapshot.state_generation,
                expected_root_generation=self.snapshot.root_generation,
                expected_physical_trust_context_generation=1,
                expected_physical_trust_context_sha256="c" * 64,
            )
        self.assertEqual(self.provider.commit_count, 1)
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_values, {401, 402}
        )

        replay = commit_challenge()
        self.assertIs(replay.outcome, TrustStateOutcome.CONFLICT)
        self.assertEqual(replay.state_generation, self.snapshot.state_generation)
        self.assertEqual(self.provider.snapshot.state_generation, self.snapshot.state_generation)
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_challenge_ids,
            {challenge.challenge_id},
        )
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_values,
            {401, 402},
        )

    def test_read_timestamp_nonce_challenge_rejects_challenge_outside_full_clock_uncertainty_window(self):
        cases = (
            (
                "issued-after-earliest",
                NOW - timedelta(milliseconds=5),
                NOW + timedelta(seconds=10),
            ),
            (
                "expires-before-latest",
                NOW - timedelta(seconds=10),
                NOW + timedelta(milliseconds=5),
            ),
        )
        for label, issued_at, expires_at in cases:
            with self.subTest(boundary=label):
                base_snapshot = replace(
                    self.snapshot,
                    physical_trust_context_generation=1,
                    physical_trust_context_sha256="c" * 64,
                    clock_uncertainty_ms=10,
                )
                snapshot = self.with_signed_sample(base_snapshot)
                provider = SyntheticTrustProvider(snapshot)
                challenge = TimestampNonceChallengeV1(
                    challenge_id=f"synthetic-read-{label}-challenge",
                    policy_domain=CLASSIC_POLICY_DOMAIN,
                    state_backend_id=snapshot.state_backend_id,
                    policy_timestamp_nonce=901 if label == "issued-after-earliest" else 1001,
                    custody_timestamp_nonce=902 if label == "issued-after-earliest" else 1002,
                    state_generation=snapshot.state_generation,
                    root_generation=snapshot.root_generation,
                    physical_trust_context_generation=1,
                    physical_trust_context_sha256="c" * 64,
                    issued_at_utc=issued_at,
                    expires_at_utc=expires_at,
                )
                provider.pending_timestamp_nonce_challenge = challenge

                with self.assertRaisesRegex(
                    OSError, "stale, expired, or already-consumed"
                ):
                    provider.read_timestamp_nonce_challenge(
                        policy_domain=CLASSIC_POLICY_DOMAIN,
                        expected_state_backend_id=snapshot.state_backend_id,
                        expected_state_generation=snapshot.state_generation,
                        expected_root_generation=snapshot.root_generation,
                        expected_physical_trust_context_generation=1,
                        expected_physical_trust_context_sha256="c" * 64,
                    )

                self.assertEqual(provider.commit_count, 0)
                self.assertEqual(provider.consumed_timestamp_nonce_challenge_ids, set())
                self.assertEqual(provider.consumed_timestamp_nonce_values, set())

    def test_read_timestamp_nonce_challenge_rejects_expiry_beyond_clock_sample_lease(self):
        snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.provider.snapshot = snapshot
        challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-read-expiry-past-clock-lease",
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=snapshot.state_backend_id,
            policy_timestamp_nonce=1101,
            custody_timestamp_nonce=1102,
            state_generation=snapshot.state_generation,
            root_generation=snapshot.root_generation,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            issued_at_utc=NOW - timedelta(seconds=1),
            expires_at_utc=snapshot.clock_sample_valid_until_utc + timedelta(seconds=1),
        )
        self.provider.pending_timestamp_nonce_challenge = challenge

        with self.assertRaisesRegex(
            OSError, "stale, expired, or already-consumed"
        ):
            self.provider.read_timestamp_nonce_challenge(
                policy_domain=CLASSIC_POLICY_DOMAIN,
                expected_state_backend_id=snapshot.state_backend_id,
                expected_state_generation=snapshot.state_generation,
                expected_root_generation=snapshot.root_generation,
                expected_physical_trust_context_generation=1,
                expected_physical_trust_context_sha256="c" * 64,
            )

        self.assertEqual(self.provider.commit_count, 0)
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(self.provider.consumed_timestamp_nonce_values, set())

    def test_read_timestamp_nonce_challenge_rejects_expired_pending_challenge(self):
        self.snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.provider.snapshot = self.snapshot
        self.provider.pending_timestamp_nonce_challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-expired-read-challenge",
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            policy_timestamp_nonce=501,
            custody_timestamp_nonce=502,
            state_generation=self.snapshot.state_generation,
            root_generation=self.snapshot.root_generation,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            issued_at_utc=NOW - timedelta(seconds=20),
            expires_at_utc=NOW - timedelta(seconds=1),
        )
        with self.assertRaisesRegex(
            OSError, "stale, expired, or already-consumed"
        ):
            self.provider.read_timestamp_nonce_challenge(
                policy_domain=CLASSIC_POLICY_DOMAIN,
                expected_state_backend_id=self.snapshot.state_backend_id,
                expected_state_generation=self.snapshot.state_generation,
                expected_root_generation=self.snapshot.root_generation,
                expected_physical_trust_context_generation=1,
                expected_physical_trust_context_sha256="c" * 64,
            )
        self.assertEqual(self.provider.commit_count, 0)
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(self.provider.consumed_timestamp_nonce_values, set())

    def test_read_timestamp_nonce_challenge_rejects_stale_snapshot_binding(self):
        self.snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.provider.snapshot = self.snapshot
        self.provider.pending_timestamp_nonce_challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-stale-snapshot-read-challenge",
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            policy_timestamp_nonce=601,
            custody_timestamp_nonce=602,
            state_generation=self.snapshot.state_generation - 1,
            root_generation=self.snapshot.root_generation,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            issued_at_utc=NOW - timedelta(seconds=1),
            expires_at_utc=NOW + timedelta(seconds=10),
        )
        with self.assertRaisesRegex(
            OSError, "snapshot binding changed"
        ):
            self.provider.read_timestamp_nonce_challenge(
                policy_domain=CLASSIC_POLICY_DOMAIN,
                expected_state_backend_id=self.snapshot.state_backend_id,
                expected_state_generation=self.snapshot.state_generation,
                expected_root_generation=self.snapshot.root_generation,
                expected_physical_trust_context_generation=1,
                expected_physical_trust_context_sha256="c" * 64,
            )
        self.assertEqual(self.provider.commit_count, 0)
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(self.provider.consumed_timestamp_nonce_values, set())

    def test_compare_and_advance_rejects_challenge_expiry_beyond_clock_sample_lease(self):
        snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        provider = SyntheticTrustProvider(snapshot)
        challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-cas-expiry-past-clock-lease",
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=snapshot.state_backend_id,
            policy_timestamp_nonce=1201,
            custody_timestamp_nonce=1202,
            state_generation=snapshot.state_generation,
            root_generation=snapshot.root_generation,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            issued_at_utc=NOW - timedelta(seconds=1),
            expires_at_utc=snapshot.clock_sample_valid_until_utc + timedelta(seconds=1),
        )
        provider.pending_timestamp_nonce_challenge = challenge

        result = provider.compare_and_advance(
            expected_state_generation=snapshot.state_generation,
            expected_trust_configuration_sha256=_trust_configuration_sha256(snapshot),
            expected_clock_sample_sha256=_clock_sample_sha256(snapshot),
            policy_domain=CLASSIC_POLICY_DOMAIN,
            root_key_id=snapshot.root_key_id,
            root_generation=snapshot.root_generation,
            policy_sequence=POLICY_SEQUENCE,
            policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
            raw_policy_envelope_bytes=self.policy_bytes,
            raw_receipt_bytes=self.receipt_bytes,
            expected_external_evidence_watermark_sha256=(
                _accepted_external_evidence_watermark_sha256(None)
            ),
            timestamp_nonce_challenge_id=challenge.challenge_id,
            timestamp_nonce_challenge_sha256=compute_timestamp_nonce_challenge_sha256(
                challenge
            ),
        )

        self.assertIs(result.outcome, TrustStateOutcome.CONFLICT)
        self.assertEqual(result.state_generation, snapshot.state_generation)
        self.assertEqual(provider.snapshot, snapshot)
        self.assertEqual(provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(provider.consumed_timestamp_nonce_values, set())
        self.assertEqual(provider.commit_count, 1)

    def test_compare_and_advance_rejects_challenge_outside_full_clock_uncertainty_window(self):
        cases = (
            (
                "issued-after-earliest",
                NOW - timedelta(milliseconds=5),
                NOW + timedelta(seconds=10),
            ),
            (
                "expires-before-latest",
                NOW - timedelta(seconds=10),
                NOW + timedelta(milliseconds=5),
            ),
        )
        for label, issued_at, expires_at in cases:
            with self.subTest(boundary=label):
                base_snapshot = replace(
                    self.snapshot,
                    physical_trust_context_generation=1,
                    physical_trust_context_sha256="c" * 64,
                    clock_uncertainty_ms=10,
                )
                snapshot = self.with_signed_sample(base_snapshot)
                provider = SyntheticTrustProvider(snapshot)
                challenge = TimestampNonceChallengeV1(
                    challenge_id=f"synthetic-{label}-challenge",
                    policy_domain=CLASSIC_POLICY_DOMAIN,
                    state_backend_id=snapshot.state_backend_id,
                    policy_timestamp_nonce=701 if label == "issued-after-earliest" else 801,
                    custody_timestamp_nonce=702 if label == "issued-after-earliest" else 802,
                    state_generation=snapshot.state_generation,
                    root_generation=snapshot.root_generation,
                    physical_trust_context_generation=1,
                    physical_trust_context_sha256="c" * 64,
                    issued_at_utc=issued_at,
                    expires_at_utc=expires_at,
                )
                provider.pending_timestamp_nonce_challenge = challenge

                result = provider.compare_and_advance(
                    expected_state_generation=snapshot.state_generation,
                    expected_trust_configuration_sha256=_trust_configuration_sha256(snapshot),
                    expected_clock_sample_sha256=_clock_sample_sha256(snapshot),
                    policy_domain=CLASSIC_POLICY_DOMAIN,
                    root_key_id=snapshot.root_key_id,
                    root_generation=snapshot.root_generation,
                    policy_sequence=POLICY_SEQUENCE,
                    policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
                    raw_policy_envelope_bytes=self.policy_bytes,
                    raw_receipt_bytes=self.receipt_bytes,
                    expected_external_evidence_watermark_sha256=(
                        _accepted_external_evidence_watermark_sha256(None)
                    ),
                    timestamp_nonce_challenge_id=challenge.challenge_id,
                    timestamp_nonce_challenge_sha256=compute_timestamp_nonce_challenge_sha256(
                        challenge
                    ),
                )

                self.assertIs(result.outcome, TrustStateOutcome.CONFLICT)
                self.assertEqual(result.state_generation, snapshot.state_generation)
                self.assertEqual(provider.snapshot, snapshot)
                self.assertEqual(provider.consumed_timestamp_nonce_challenge_ids, set())
                self.assertEqual(provider.consumed_timestamp_nonce_values, set())
                self.assertEqual(provider.commit_count, 1)

    def test_persisted_watermark_backend_mismatch_is_rejected_by_watermark_validator(self):
        watermark = ExternalEvidenceWatermarkV1(
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id="another-synthetic-cas-store",
            log_id="synthetic-log",
            log_key_id="synthetic-log-key",
            log_public_key_sha256="a" * 64,
            ledger_tree_size=1,
            ledger_root_sha256="b" * 64,
            ledger_checkpoint_sha256="c" * 64,
            registry_id="synthetic-registry",
            registry_root_key_id="synthetic-registry-root",
            registry_root_public_key_sha256="d" * 64,
            registry_sequence=1,
            registry_sha256="e" * 64,
        )
        snapshot = replace(
            self.snapshot,
            accepted_external_evidence_watermark=watermark,
        )

        with self.assertRaisesRegex(
            TrustStateRejected,
            "persisted external evidence watermark is not bound to the exact policy domain and state backend",
        ):
            _validated_external_evidence_watermark(
                snapshot,
                _accepted_external_evidence_watermark_sha256(watermark),
                None,
            )

    def test_same_size_ledger_checkpoint_requires_exact_old_checkpoint(self):
        raw_current_checkpoint = b"current-signed-checkpoint"
        raw_stale_old_checkpoint = b"stale-old-checkpoint"
        raw_registry = b"signed-registry"
        current = ExternalEvidenceWatermarkV1(
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            log_id="synthetic-log",
            log_key_id="synthetic-log-key",
            log_public_key_sha256="a" * 64,
            ledger_tree_size=2,
            ledger_root_sha256="b" * 64,
            ledger_checkpoint_sha256=hashlib.sha256(raw_current_checkpoint).hexdigest(),
            registry_id="synthetic-registry",
            registry_root_key_id="synthetic-registry-root",
            registry_root_public_key_sha256="d" * 64,
            registry_sequence=1,
            registry_sha256=hashlib.sha256(raw_registry).hexdigest(),
        )
        snapshot = replace(
            self.snapshot,
            accepted_external_evidence_watermark=current,
        )
        raw_receipt = b"synthetic-stale-checkpoint-receipt"
        raw_policy = b"synthetic-stale-checkpoint-policy"
        raw_artifact = b"synthetic-stale-checkpoint-artifact"
        raw_signature = b"synthetic-stale-checkpoint-signature"
        advance = ExternalEvidenceAdvanceV1(
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=self.snapshot.state_backend_id,
            log_id=current.log_id,
            log_key_id=current.log_key_id,
            log_public_key_sha256=current.log_public_key_sha256,
            old_tree_size=1,
            old_root_sha256="f" * 64,
            old_checkpoint_sha256=hashlib.sha256(raw_stale_old_checkpoint).hexdigest(),
            new_tree_size=2,
            new_root_sha256=current.ledger_root_sha256,
            new_checkpoint_sha256=current.ledger_checkpoint_sha256,
            registry_id=current.registry_id,
            registry_root_key_id=current.registry_root_key_id,
            registry_root_public_key_sha256=current.registry_root_public_key_sha256,
            registry_sequence=current.registry_sequence,
            registry_sha256=current.registry_sha256,
            raw_manifest_bytes=b"manifest",
            raw_ledger_entry_bytes=b"ledger-entry",
            raw_inclusion_proof_bytes=b"inclusion-proof",
            raw_old_checkpoint_bytes=raw_stale_old_checkpoint,
            raw_new_checkpoint_bytes=raw_current_checkpoint,
            raw_consistency_proof_bytes=b"consistency-proof",
            raw_registry_bytes=raw_registry,
            raw_witness_statement_bytes=(b"witness-statement-1", b"witness-statement-2"),
            receipt_sha256=hashlib.sha256(raw_receipt).hexdigest(),
            policy_envelope_sha256=hashlib.sha256(raw_policy).hexdigest(),
            raw_receipt_bytes=raw_receipt,
            raw_policy_envelope_bytes=raw_policy,
            raw_custody_record_bytes=b"synthetic-custody-record",
            raw_portfolio_bytes=b"synthetic-portfolio",
            raw_custody_signature_bytes=b"synthetic-custody-signature",
            custodian_key_id="synthetic-custodian",
            raw_timestamp_token_der=b"synthetic-custody-timestamp-token",
            raw_policy_timestamp_token_der=b"synthetic-policy-timestamp-token",
            raw_artifact_bytes_by_sha256=((hashlib.sha256(raw_artifact).hexdigest(), raw_artifact),),
            raw_signature_bytes_by_sha256=((hashlib.sha256(raw_signature).hexdigest(), raw_signature),),
        )

        with self.assertRaisesRegex(
            TrustStateRejected,
            "new ledger checkpoint does not extend the exact persisted checkpoint",
        ):
            _validated_external_evidence_watermark(
                snapshot,
                _accepted_external_evidence_watermark_sha256(current),
                advance,
            )

    def test_clock_sample_signature_and_exact_bytes_are_verified_before_commit(self):
        document = json.loads(self.snapshot.clock_sample_envelope_bytes)
        document["signature"]["signature_b64"] = base64.b64encode(
            bytes(64)
        ).decode("ascii")
        self.provider.snapshot = replace(
            self.snapshot,
            clock_sample_envelope_bytes=_canonical(document),
        )
        with self.assertRaisesRegex(
            ValueError,
            "clock sample Ed25519 signature verification failed",
        ):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_clock_sample_rejects_duplicate_keys_and_noncanonical_bytes(self):
        self.provider.snapshot = replace(
            self.snapshot,
            clock_sample_envelope_bytes=b'{"schema":"one","schema":"two"}',
        )
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            self.inspect()
        self.provider.snapshot = replace(
            self.snapshot,
            clock_sample_envelope_bytes=b" " + self.clock_sample_envelope_bytes,
        )
        with self.assertRaisesRegex(ValueError, "not canonical JSON"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_clock_sample_key_fingerprint_is_part_of_trust_configuration_digest(self):
        replacement_key = Ed25519PrivateKey.generate().public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        changed = replace(
            self.snapshot,
            clock_sample_public_key_bytes=replacement_key,
        )
        self.assertNotEqual(
            _trust_configuration_sha256(self.snapshot),
            _trust_configuration_sha256(changed),
        )

    def test_clock_sample_claims_must_match_provider_snapshot(self):
        document = json.loads(self.snapshot.clock_sample_envelope_bytes)
        document["clock_source_id"] = "attacker-clock"
        unsigned = dict(document)
        unsigned.pop("signature")
        document["signature"]["signature_b64"] = base64.b64encode(
            self.clock_private_key.sign(
                b"ORIGEN_CLOCK_SAMPLE_V1\x00" + _canonical(unsigned)
            )
        ).decode("ascii")
        self.provider.snapshot = replace(
            self.snapshot,
            clock_sample_envelope_bytes=_canonical(document),
        )
        with self.assertRaisesRegex(
            ValueError,
            "clock sample attestation source does not match provider snapshot",
        ):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_clock_key_must_be_authorized_by_root_signed_policy(self):
        policy_bytes, root_public = signed_v3_policy(self.receipt_public_key)
        self.provider.snapshot = replace(
            self.snapshot,
            root_public_key_bytes=root_public,
        )
        self.policy_bytes = policy_bytes
        with self.assertRaisesRegex(
            ValueError,
            "does not contain exactly one clock-source key",
        ):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_revoked_clock_key_in_root_signed_policy_is_rejected(self):
        clock_authorization = self.clock_policy_key_entry(revoked=True)
        policy_bytes, root_public = signed_v3_policy(
            self.receipt_public_key,
            additional_issuer_keys=(clock_authorization,),
        )
        self.provider.snapshot = replace(
            self.snapshot,
            root_public_key_bytes=root_public,
        )
        self.policy_bytes = policy_bytes
        with self.assertRaisesRegex(ValueError, "clock sample key is revoked"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_valid_policy_and_receipt_atomically_advance_but_remain_blocked(self):
        result = self.inspect()
        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)
        self.assertEqual(result.policy_sequence, POLICY_SEQUENCE)
        self.assertEqual(result.state_generation_before, 7)
        self.assertEqual(result.state_generation_after, 8)
        self.assertIs(result.state_outcome, TrustStateOutcome.ADVANCED)
        self.assertEqual(self.provider.snapshot.accepted_policy_sequence, POLICY_SEQUENCE)
        self.assertEqual(self.provider.snapshot.trusted_time_latest_utc, NOW)
        self.assertEqual(
            self.provider.snapshot.accepted_policy_envelope_sha256,
            result.policy_envelope_sha256,
        )
        self.assertNotIn("AUTHENTICATED", ProvenanceStatus.__members__)
        expected_configuration = _trust_configuration_sha256(self.snapshot)
        self.assertEqual(
            self.provider.last_commit_arguments["expected_trust_configuration_sha256"],
            expected_configuration,
        )
        self.assertEqual(result.trust_configuration_sha256, expected_configuration)
        expected_clock_sample = _clock_sample_sha256(self.snapshot)
        self.assertEqual(
            self.provider.last_commit_arguments["expected_clock_sample_sha256"],
            expected_clock_sample,
        )
        self.assertEqual(result.clock_sample_sha256, expected_clock_sample)
        self.assertEqual(
            result.clock_sample_valid_until_utc,
            self.snapshot.clock_sample_valid_until_utc,
        )

    def test_independent_boundary_reverifies_exact_bytes_with_provider_owned_context(self):
        with patch(
            "origen.deployment_trust_provider_v1._verify_independent_provenance_with_explicit_context",
            wraps=_verify_independent_provenance_with_explicit_context,
        ) as boundary:
            result = self.inspect()

        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)
        self.assertEqual(boundary.call_count, 1)
        args, kwargs = boundary.call_args
        self.assertEqual(args, (self.receipt_bytes,))
        self.assertEqual(kwargs["signed_policy_envelope_bytes"], self.policy_bytes)
        self.assertEqual(
            kwargs["pinned_root_public_key_bytes"],
            self.snapshot.root_public_key_bytes,
        )
        self.assertEqual(kwargs["expected_root_key_id"], self.snapshot.root_key_id)
        self.assertEqual(
            kwargs["minimum_policy_sequence"],
            max(self.snapshot.minimum_policy_sequence, self.snapshot.accepted_policy_sequence),
        )
        self.assertEqual(kwargs["verification_time"], self.snapshot.trusted_time_utc)
        self.assertNotIn("verified_policy", kwargs)
        self.assertNotIn("verified_receipt", kwargs)
        self.assertEqual(self.provider.commit_count, 1)

    def test_unexpected_future_authenticated_status_never_reaches_provider_cas(self):
        class FutureProvenanceStatus(Enum):
            BLOCKED_PROVENANCE = "BLOCKED_PROVENANCE"
            AUTHENTICATED = "AUTHENTICATED"

        with patch(
            "origen.deployment_trust_provider_v1._verify_independent_provenance_with_explicit_context",
            return_value=FutureProvenanceStatus.AUTHENTICATED,
        ):
            with self.assertRaisesRegex(
                RuntimeError,
                "independent provenance gate returned an unsupported non-blocked status",
            ):
                self.inspect()

        self.assertEqual(self.provider.commit_count, 0)
        self.assertEqual(self.provider.snapshot.state_generation, self.snapshot.state_generation)
        self.assertEqual(
            self.provider.snapshot.accepted_policy_sequence,
            self.snapshot.accepted_policy_sequence,
        )

    def test_same_sequence_and_same_exact_digest_is_idempotent(self):
        import hashlib
        self.provider.snapshot = self.with_signed_sample(
            self.snapshot,
            minimum_policy_sequence=POLICY_SEQUENCE - 1,
            accepted_policy_sequence=POLICY_SEQUENCE,
            accepted_policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
            trusted_time_utc=NOW - timedelta(seconds=1),
        )
        result = self.inspect()
        self.assertIs(result.state_outcome, TrustStateOutcome.IDEMPOTENT)
        self.assertEqual(result.state_generation_before, result.state_generation_after)
        self.assertEqual(self.provider.commit_count, 1)

    def test_same_sequence_inspection_persists_later_clock_watermark(self):
        import hashlib
        self.provider.snapshot = self.with_signed_sample(
            self.snapshot,
            minimum_policy_sequence=POLICY_SEQUENCE - 1,
            accepted_policy_sequence=POLICY_SEQUENCE,
            accepted_policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
            trusted_time_latest_utc=NOW,
            trusted_time_utc=NOW + timedelta(seconds=10),
        )
        result = self.inspect()
        self.assertIs(result.state_outcome, TrustStateOutcome.TIME_ADVANCED)
        self.assertEqual(result.state_generation_before, 7)
        self.assertEqual(result.state_generation_after, 8)
        self.assertEqual(
            self.provider.snapshot.trusted_time_latest_utc,
            NOW + timedelta(seconds=10),
        )
        self.assertEqual(
            self.provider.snapshot.accepted_policy_sequence,
            POLICY_SEQUENCE,
        )

    def test_clock_rollback_after_later_idempotent_inspection_is_rejected(self):
        import hashlib
        self.provider.snapshot = self.with_signed_sample(
            self.snapshot,
            minimum_policy_sequence=POLICY_SEQUENCE - 1,
            accepted_policy_sequence=POLICY_SEQUENCE,
            accepted_policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
            trusted_time_latest_utc=NOW,
            trusted_time_utc=NOW + timedelta(seconds=10),
        )
        first = self.inspect()
        self.assertIs(first.state_outcome, TrustStateOutcome.TIME_ADVANCED)
        self.provider.snapshot = self.with_signed_sample(
            self.provider.snapshot,
            trusted_time_utc=NOW + timedelta(seconds=2),
        )
        with self.assertRaisesRegex(
            TrustStateRejected,
            "trusted-time interval regressed behind the persisted time watermark",
        ):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 1)

    def test_same_sequence_idempotency_rejects_trusted_clock_rollback(self):
        import hashlib
        self.provider.snapshot = self.with_signed_sample(
            self.snapshot,
            minimum_policy_sequence=POLICY_SEQUENCE - 1,
            accepted_policy_sequence=POLICY_SEQUENCE,
            accepted_policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
            trusted_time_latest_utc=NOW - timedelta(seconds=1),
            trusted_time_utc=NOW - timedelta(seconds=2),
        )
        with self.assertRaisesRegex(
            TrustStateRejected,
            "trusted-time interval regressed behind the persisted time watermark",
        ):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_same_sequence_with_different_valid_envelope_is_equivocation(self):
        root_private = Ed25519PrivateKey.generate()
        first, root_public = signed_v3_policy(
            self.receipt_public_key,
            root_private=root_private,
            expires_at_utc="2026-12-01T00:00:00Z",
            additional_issuer_keys=(self.clock_policy_key_entry(),),
        )
        second, _ = signed_v3_policy(
            self.receipt_public_key,
            root_private=root_private,
            expires_at_utc="2026-12-02T00:00:00Z",
            additional_issuer_keys=(self.clock_policy_key_entry(),),
        )
        import hashlib
        self.provider.snapshot = replace(
            self.snapshot,
            root_public_key_bytes=root_public,
            minimum_policy_sequence=POLICY_SEQUENCE,
            accepted_policy_sequence=POLICY_SEQUENCE,
            accepted_policy_envelope_sha256=hashlib.sha256(first).hexdigest(),
        )
        with self.assertRaisesRegex(TrustStateRejected, "different envelope digest"):
            self.inspect(signed_policy_envelope_bytes=second)
        self.assertEqual(self.provider.commit_count, 0)

    def test_lower_sequence_is_rejected_before_provider_commit(self):
        self.provider.snapshot = replace(
            self.snapshot,
            minimum_policy_sequence=POLICY_SEQUENCE + 1,
            accepted_policy_sequence=POLICY_SEQUENCE + 1,
            accepted_policy_envelope_sha256="c" * 64,
        )
        with self.assertRaisesRegex(ValueError, "below the externally pinned minimum"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_cas_generation_race_fails_closed(self):
        self.provider.race_before_commit = True
        with self.assertRaisesRegex(TrustStateRejected, "compare-and-advance rejected"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 1)

    def test_concurrent_cas_calls_with_same_generation_have_one_winner(self):
        barrier = threading.Barrier(2)
        original_compare = self.provider.compare_and_advance
        commits = []
        commits_lock = threading.Lock()

        def synchronize_before_atomic_commit():
            barrier.wait(timeout=10)

        def capture_compare(**kwargs):
            result = original_compare(**kwargs)
            with commits_lock:
                commits.append(result)
            return result

        # Both calls observe the same expected generation before either can
        # enter the serialized compare-and-advance section.
        self.provider._before_atomic_commit = synchronize_before_atomic_commit
        self.provider.compare_and_advance = capture_compare
        successes = []
        rejections = []
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(self.inspect) for _ in range(2)]
            for future in futures:
                try:
                    successes.append(future.result(timeout=15))
                except TrustStateRejected as exc:
                    rejections.append(exc)

        self.assertEqual(len(successes), 1)
        self.assertEqual(len(rejections), 1)
        self.assertEqual(len(commits), 2)
        self.assertCountEqual(
            [commit.outcome for commit in commits],
            [TrustStateOutcome.ADVANCED, TrustStateOutcome.CONFLICT],
        )
        self.assertEqual(
            self.provider.snapshot.state_generation,
            self.snapshot.state_generation + 1,
        )
        self.assertEqual(
            self.provider.snapshot.accepted_policy_sequence,
            POLICY_SEQUENCE,
        )
        self.assertEqual(
            self.provider.snapshot.accepted_policy_envelope_sha256,
            hashlib.sha256(self.policy_bytes).hexdigest(),
        )
        self.assertEqual(self.provider.snapshot.trusted_time_latest_utc, NOW)
        self.assertEqual(self.provider.commit_count, 2)

    def test_provider_read_failure_fails_closed(self):
        self.provider.fail_read = True
        with self.assertRaises(TrustProviderUnavailable):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_provider_durable_commit_failure_fails_closed(self):
        self.provider.fail_commit = True
        with self.assertRaises(TrustProviderUnavailable):
            self.inspect()

    def test_tampered_receipt_never_advances_monotonic_state(self):
        document = json.loads(self.receipt_bytes)
        document["artifacts"][0]["sha256"] = "f" * 64
        tampered = json.dumps(
            document, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        ).encode("ascii")
        with self.assertRaisesRegex(ValueError, "signature verification failed"):
            self.inspect(original_receipt_bytes=tampered)
        self.assertEqual(self.provider.commit_count, 0)

    def test_uncertainty_interval_must_not_cross_policy_activation(self):
        activation = NOW - timedelta(milliseconds=30)
        self.policy_bytes, self.root_public_key = signed_v3_policy(
            self.receipt_public_key,
            root_private=None,
            not_before_utc=activation.isoformat().replace("+00:00", "Z"),
            additional_issuer_keys=(self.clock_policy_key_entry(),),
        )
        self.provider.snapshot = self.with_signed_sample(
            self.snapshot,
            root_public_key_bytes=self.root_public_key,
            clock_uncertainty_ms=40,
            maximum_clock_uncertainty_ms=40,
        )
        with self.assertRaisesRegex(ValueError, "uncertainty interval crosses"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_uncertainty_interval_must_prove_receipt_precedes_verification(self):
        self.provider.snapshot = self.with_signed_sample(
            self.snapshot,
            trusted_time_latest_utc=NOW - timedelta(hours=2),
            clock_uncertainty_ms=60 * 60 * 1000,
            maximum_clock_uncertainty_ms=60 * 60 * 1000,
            clock_sample_valid_until_utc=NOW + timedelta(hours=1, minutes=1),
            maximum_clock_sample_age_ms=4_000_000,
        )
        with self.assertRaisesRegex(ValueError, "not provably before"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_uncertainty_interval_must_not_cross_policy_expiry(self):
        self.policy_bytes, self.root_public_key = signed_v3_policy(
            self.receipt_public_key,
            expires_at_utc="2026-11-23T04:00:00.500Z",
            additional_issuer_keys=(self.clock_policy_key_entry(),),
        )
        self.provider.snapshot = self.with_signed_sample(
            self.snapshot,
            root_public_key_bytes=self.root_public_key,
            clock_uncertainty_ms=1000,
            maximum_clock_uncertainty_ms=1000,
        )
        with self.assertRaisesRegex(ValueError, "uncertainty interval crosses"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_clock_uncertainty_above_provisioned_limit_is_rejected(self):
        self.provider.snapshot = replace(
            self.snapshot,
            clock_uncertainty_ms=101,
            maximum_clock_uncertainty_ms=100,
        )
        with self.assertRaisesRegex(ValueError, "exceeds the provisioned maximum"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_snapshot_rejects_boolean_sequence_and_wrong_domain(self):
        self.provider.snapshot = replace(
            self.snapshot,
            minimum_policy_sequence=True,
        )
        with self.assertRaisesRegex(ValueError, "minimum_policy_sequence must be an exact integer"):
            self.inspect()
        self.provider.snapshot = replace(
            self.snapshot,
            policy_domain="origen.chispazo.de-las-tres.provenance",
        )
        with self.assertRaisesRegex(ValueError, "fixed CLASSIC domain"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_snapshot_rejects_non_utc_clock_and_missing_provisioning_digest(self):
        self.provider.snapshot = replace(
            self.snapshot,
            trusted_time_utc=NOW.replace(tzinfo=timezone(timedelta(0), name="noncanonical-utc")),
        )
        with self.assertRaisesRegex(ValueError, "exact normalized UTC"):
            self.inspect()
        self.provider.snapshot = replace(
            self.snapshot,
            provisioning_record_sha256="not-a-digest",
        )
        with self.assertRaisesRegex(ValueError, "lowercase SHA-256"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_higher_sequence_rejects_trusted_clock_rollback_before_commit(self):
        self.provider.snapshot = replace(
            self.snapshot,
            trusted_time_latest_utc=NOW + timedelta(milliseconds=1),
        )
        with self.assertRaisesRegex(TrustStateRejected, "regressed behind the persisted time watermark"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_provider_cas_rejects_clock_floor_race(self):
        original = self.provider.compare_and_advance

        def regressed_floor(**kwargs):
            self.provider.snapshot = replace(
                self.provider.snapshot,
                trusted_time_latest_utc=NOW + timedelta(milliseconds=1),
            )
            return original(**kwargs)

        self.provider.compare_and_advance = regressed_floor
        with self.assertRaisesRegex(TrustStateRejected, "compare-and-advance"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 1)
        self.assertEqual(
            self.provider.snapshot.accepted_policy_sequence,
            POLICY_SEQUENCE - 1,
        )

    def test_snapshot_rejects_missing_accepted_time_for_nonempty_sequence(self):
        self.provider.snapshot = replace(
            self.snapshot,
            trusted_time_latest_utc=None,
        )
        with self.assertRaisesRegex(ValueError, "requires an exact normalized UTC trusted-time watermark"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_provider_commit_must_bind_candidate_time_upper_bound(self):
        original = self.provider.compare_and_advance

        def wrong_time(**kwargs):
            commit = original(**kwargs)
            return replace(
                commit,
                trusted_time_latest_utc=NOW - timedelta(seconds=2),
            )

        self.provider.compare_and_advance = wrong_time
        with self.assertRaisesRegex(TrustStateRejected, "atomically commit the exact policy/time/evidence state transition"):
            self.inspect()


    def test_clock_sample_expiry_and_maximum_age_are_enforced_before_commit(self):
        self.provider.snapshot = self.with_signed_sample(
            self.snapshot,
            clock_sample_valid_until_utc=NOW - timedelta(microseconds=1),
        )
        with self.assertRaisesRegex(ValueError, "provider clock sample lease is already expired"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

        self.provider.snapshot = self.with_signed_sample(
            self.snapshot,
            clock_sample_valid_until_utc=NOW + timedelta(seconds=121),
            maximum_clock_sample_age_ms=120_000,
        )
        with self.assertRaisesRegex(ValueError, "exceeds the provisioned maximum age"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)

    def test_clock_uncertainty_interval_must_fit_inside_sample_lease(self):
        self.provider.snapshot = self.with_signed_sample(
            self.snapshot,
            clock_uncertainty_ms=61_000,
            maximum_clock_uncertainty_ms=61_000,
            clock_sample_valid_until_utc=NOW + timedelta(seconds=60),
            maximum_clock_sample_age_ms=120_000,
        )
        with self.assertRaisesRegex(ValueError, "uncertainty interval exceeds the provider clock sample lease"):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 0)


    def test_provider_rejects_sample_lease_expired_at_cas_time(self):
        # The snapshot was valid when read, but the provider's authoritative
        # clock has passed the source-issued lease by the time CAS executes.
        self.provider.commit_time_utc = NOW + timedelta(seconds=61)
        with self.assertRaisesRegex(
            TrustStateRejected,
            "rejected a stale, regressed, or equivocal state",
        ):
            self.inspect()
        self.assertEqual(self.provider.commit_count, 1)
        self.assertEqual(
            self.provider.snapshot.accepted_policy_sequence,
            POLICY_SEQUENCE - 1,
        )

    def test_provider_rejects_clock_sample_drift_between_read_and_cas(self):
        original_read = self.provider.read_snapshot
        mutations = (
            ("clock_sample_id", "synthetic-clock-sample-0002"),
            ("trusted_time_utc", NOW + timedelta(seconds=1)),
            ("clock_uncertainty_ms", 1),
            ("clock_sample_valid_until_utc", NOW + timedelta(seconds=61)),
        )
        for field, replacement_value in mutations:
            with self.subTest(field=field):
                self.provider.snapshot = self.snapshot
                def read_then_mutate(*, policy_domain):
                    observed = original_read(policy_domain=policy_domain)
                    self.provider.snapshot = replace(
                        self.provider.snapshot,
                        **{field: replacement_value},
                    )
                    return observed
                self.provider.read_snapshot = read_then_mutate
                with self.assertRaisesRegex(
                    TrustStateRejected,
                    "rejected a stale, regressed, or equivocal state",
                ):
                    self.inspect()
                self.assertEqual(
                    self.provider.snapshot.accepted_policy_sequence,
                    POLICY_SEQUENCE - 1,
                )
                self.provider.read_snapshot = original_read
                self.provider.commit_count = 0

    def test_provider_rejects_trust_configuration_drift_without_generation_change(self):
        original_read = self.provider.read_snapshot
        mutations = (
            ("root_public_key_bytes", bytes([153]) * 32),
            ("provisioning_record_sha256", "c" * 64),
            ("clock_source_id", "replacement-clock"),
            ("clock_sample_key_id", "replacement-clock-key"),
            ("clock_sample_public_key_bytes", bytes([154]) * 32),
            ("state_backend_id", "replacement-backend"),
        )
        for field, replacement_value in mutations:
            with self.subTest(field=field):
                self.provider.snapshot = self.snapshot
                def read_then_mutate(*, policy_domain):
                    observed = original_read(policy_domain=policy_domain)
                    self.provider.snapshot = replace(
                        self.provider.snapshot,
                        **{field: replacement_value},
                    )
                    return observed
                self.provider.read_snapshot = read_then_mutate
                with self.assertRaisesRegex(
                    TrustStateRejected,
                    "compare-and-advance rejected a stale, regressed, or equivocal state",
                ):
                    self.inspect()
                self.assertEqual(
                    self.provider.snapshot.accepted_policy_sequence,
                    POLICY_SEQUENCE - 1,
                )
                self.assertEqual(self.provider.commit_count, 1)
                self.provider.read_snapshot = original_read
                self.provider.commit_count = 0

    def test_provider_commit_must_bind_exact_policy_digest(self):
        original = self.provider.compare_and_advance

        def wrong_digest(**kwargs):
            commit = original(**kwargs)
            return replace(commit, policy_envelope_sha256="f" * 64)

        self.provider.compare_and_advance = wrong_digest
        with self.assertRaisesRegex(TrustStateRejected, "does not bind the exact verified policy"):
            self.inspect()

    def test_provider_snapshot_override_is_rejected_at_application_boundary(self):
        # The deployment provider, not the request caller, must be the sole
        # source of the snapshot used for policy, clock and CAS verification.
        with self.assertRaisesRegex(TypeError, "unexpected keyword argument"):
            self.inspect(provider_snapshot=self.snapshot)

    def test_each_inspection_reads_exactly_one_snapshot_from_provider(self):
        result = self.inspect()
        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)
        self.assertEqual(self.provider.read_count, 1)
        self.assertEqual(self.provider.commit_count, 1)


    def test_public_provider_entrypoint_does_not_accept_caller_provider(self):
        self.assertNotIn(
            "provider",
            inspect.signature(inspect_receipt_with_deployment_trust_provider).parameters,
        )


    def test_public_provider_facade_fails_closed_without_out_of_band_provider(self):
        with patch(
            "origen.deployment_trust_provider_bootstrap._load_deployment_trust_provider",
            return_value=None,
        ):
            with self.assertRaisesRegex(
                TrustProviderUnavailable,
                "not out-of-band provisioned",
            ):
                inspect_receipt_with_deployment_trust_provider(
                    self.receipt_bytes,
                    self.policy_bytes,
                )

    def test_public_provider_facade_uses_only_deployment_bootstrap(self):
        with patch(
            "origen.deployment_trust_provider_bootstrap._load_deployment_trust_provider",
            return_value=self.provider,
        ):
            result = inspect_receipt_with_deployment_trust_provider(
                self.receipt_bytes,
                self.policy_bytes,
            )
        self.assertIs(result.provenance_status, ProvenanceStatus.BLOCKED_PROVENANCE)
        self.assertEqual(self.provider.read_count, 1)
        self.assertEqual(self.provider.commit_count, 1)

    def test_public_provider_facade_rejects_caller_provider_keyword(self):
        with self.assertRaisesRegex(TypeError, "unexpected keyword argument"):
            inspect_receipt_with_deployment_trust_provider(
                self.receipt_bytes,
                self.policy_bytes,
                provider=self.provider,
            )


    def test_public_provider_facade_fails_closed_on_bootstrap_store_outage(self):
        with patch(
            "origen.deployment_trust_provider_bootstrap._load_deployment_trust_provider",
            side_effect=OSError("synthetic bootstrap store outage"),
        ):
            with self.assertRaisesRegex(
                TrustProviderUnavailable,
                "bootstrap could not be loaded",
            ):
                inspect_receipt_with_deployment_trust_provider(
                    self.receipt_bytes,
                    self.policy_bytes,
                )


    def test_public_receipt_only_facade_cannot_advance_external_ledger_watermark(self):
        # Ledger/witness state may advance only after the complete physical
        # custody + RFC3161 + transparency-ledger + witness composition has
        # verified the exact evidence bytes. A receipt-only API must not accept
        # a caller-created watermark advance.
        self.assertNotIn(
            "external_evidence_advance",
            inspect.signature(
                inspect_receipt_with_deployment_trust_provider
            ).parameters,
        )
        with self.assertRaisesRegex(TypeError, "unexpected keyword argument"):
            inspect_receipt_with_deployment_trust_provider(
                self.receipt_bytes,
                self.policy_bytes,
                external_evidence_advance=object(),
            )


    def test_provider_cas_derives_time_from_authenticated_snapshot_without_caller_time_inputs(self):
        self.inspect()
        parameters = inspect.signature(
            DeploymentTrustProvider.compare_and_advance
        ).parameters
        self.assertNotIn("accepted_at_utc", parameters)
        self.assertNotIn("clock_uncertainty_ms", parameters)
        self.assertNotIn("accepted_at_utc", self.provider.last_commit_arguments)
        self.assertNotIn("clock_uncertainty_ms", self.provider.last_commit_arguments)
        self.assertEqual(self.provider.snapshot.trusted_time_latest_utc, NOW)

    def test_read_timestamp_nonce_challenge_waits_for_concurrent_cas_and_rechecks_generation(self):
        snapshot = replace(
            self.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.provider.snapshot = snapshot
        challenge = TimestampNonceChallengeV1(
            challenge_id="synthetic-read-racing-cas",
            policy_domain=CLASSIC_POLICY_DOMAIN,
            state_backend_id=snapshot.state_backend_id,
            policy_timestamp_nonce=1301,
            custody_timestamp_nonce=1302,
            state_generation=snapshot.state_generation,
            root_generation=snapshot.root_generation,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
            issued_at_utc=NOW - timedelta(seconds=1),
            expires_at_utc=NOW + timedelta(seconds=10),
        )
        self.provider.pending_timestamp_nonce_challenge = challenge

        underlying_lock = self.provider._commit_lock
        underlying_lock.acquire()

        class ObservedLock:
            def __init__(self, lock):
                self.lock = lock
                self.acquire_attempted = threading.Event()

            def __enter__(self):
                self.acquire_attempted.set()
                self.lock.acquire()
                return self

            def __exit__(self, exc_type, exc, traceback):
                self.lock.release()

        observed_lock = ObservedLock(underlying_lock)
        self.provider._commit_lock = observed_lock
        started = threading.Event()
        finished = threading.Event()
        result = {}

        def read_challenge():
            started.set()
            try:
                result["challenge"] = self.provider.read_timestamp_nonce_challenge(
                    policy_domain=CLASSIC_POLICY_DOMAIN,
                    expected_state_backend_id=snapshot.state_backend_id,
                    expected_state_generation=snapshot.state_generation,
                    expected_root_generation=snapshot.root_generation,
                    expected_physical_trust_context_generation=1,
                    expected_physical_trust_context_sha256="c" * 64,
                )
            except BaseException as exc:
                result["error"] = exc
            finally:
                finished.set()

        worker = threading.Thread(target=read_challenge, daemon=True)
        worker.start()
        commit = None
        try:
            self.assertTrue(started.wait(timeout=2))
            lock_attempted = observed_lock.acquire_attempted.wait(timeout=2)
            finished_before_cas = finished.is_set()
            # Execute the provider's actual CAS critical-section body while
            # holding the same lock, simulating a concurrent generation winner.
            commit = self.provider._compare_and_advance_locked(
                expected_state_generation=snapshot.state_generation,
                expected_trust_configuration_sha256=_trust_configuration_sha256(snapshot),
                expected_clock_sample_sha256=_clock_sample_sha256(snapshot),
                policy_domain=CLASSIC_POLICY_DOMAIN,
                root_key_id=snapshot.root_key_id,
                root_generation=snapshot.root_generation,
                policy_sequence=POLICY_SEQUENCE,
                policy_envelope_sha256=hashlib.sha256(self.policy_bytes).hexdigest(),
                raw_policy_envelope_bytes=self.policy_bytes,
                raw_receipt_bytes=self.receipt_bytes,
                expected_external_evidence_watermark_sha256=(
                    _accepted_external_evidence_watermark_sha256(None)
                ),
            )
        finally:
            underlying_lock.release()
            worker.join(timeout=2)

        self.assertTrue(
            lock_attempted,
            "nonce-challenge read must acquire the same lock as provider CAS",
        )
        self.assertFalse(
            finished_before_cas,
            "nonce-challenge read must not return while a CAS holds the state lock",
        )
        self.assertFalse(worker.is_alive(), "nonce-challenge reader did not finish")
        self.assertIs(commit.outcome, TrustStateOutcome.ADVANCED)
        self.assertEqual(commit.state_generation, snapshot.state_generation + 1)
        self.assertNotIn("challenge", result)
        self.assertIsInstance(result.get("error"), OSError)
        self.assertRegex(str(result["error"]), "snapshot binding changed")
        self.assertEqual(self.provider.pending_timestamp_nonce_challenge, challenge)
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(self.provider.consumed_timestamp_nonce_values, set())
        self.assertEqual(self.provider.commit_count, 1)


    def test_provider_cas_contract_requires_exact_policy_receipt_bytes_and_provider_owned_clock(self):
        parameters = inspect.signature(
            DeploymentTrustProvider.compare_and_advance
        ).parameters
        self.assertIn("raw_policy_envelope_bytes", parameters)
        self.assertIn("raw_receipt_bytes", parameters)
        self.assertNotIn("accepted_at_utc", parameters)
        self.assertNotIn("clock_uncertainty_ms", parameters)
        self.assertIn(
            "receipt_sha256",
            inspect.signature(DeploymentTrustCommit).parameters,
        )

    def test_inspection_passes_exact_signed_bytes_and_provider_commit_binds_receipt(self):
        self.inspect()
        self.assertEqual(
            self.provider.last_commit_arguments["raw_policy_envelope_bytes"],
            self.policy_bytes,
        )
        self.assertEqual(
            self.provider.last_commit_arguments["raw_receipt_bytes"],
            self.receipt_bytes,
        )
        self.assertEqual(
            self.provider.last_commit_result.receipt_sha256,
            hashlib.sha256(self.receipt_bytes).hexdigest(),
        )

    def test_provider_cas_rejects_tampered_policy_or_receipt_before_state_mutation(self):
        for field, original in (
            ("raw_policy_envelope_bytes", self.policy_bytes),
            ("raw_receipt_bytes", self.receipt_bytes),
        ):
            with self.subTest(field=field):
                provider = SyntheticTrustProvider(self.snapshot)
                changed = bytes([original[0] ^ 1]) + original[1:]
                arguments = {
                    "expected_state_generation": self.snapshot.state_generation,
                    "expected_trust_configuration_sha256": _trust_configuration_sha256(self.snapshot),
                    "expected_clock_sample_sha256": _clock_sample_sha256(self.snapshot),
                    "policy_domain": CLASSIC_POLICY_DOMAIN,
                    "root_key_id": self.snapshot.root_key_id,
                    "root_generation": self.snapshot.root_generation,
                    "policy_sequence": POLICY_SEQUENCE,
                    "policy_envelope_sha256": hashlib.sha256(self.policy_bytes).hexdigest(),
                    "raw_policy_envelope_bytes": self.policy_bytes,
                    "raw_receipt_bytes": self.receipt_bytes,
                    "expected_external_evidence_watermark_sha256": (
                        _accepted_external_evidence_watermark_sha256(None)
                    ),
                }
                arguments[field] = changed
                result = provider.compare_and_advance(**arguments)
                self.assertIs(result.outcome, TrustStateOutcome.CONFLICT)
                self.assertEqual(provider.snapshot, self.snapshot)
                self.assertEqual(provider.consumed_timestamp_nonce_challenge_ids, set())
                self.assertEqual(provider.consumed_timestamp_nonce_values, set())


    def test_provider_cas_rejects_policy_expiry_inside_full_clock_uncertainty_window(self):
        # Bypass the application preflight and attack the provider CAS boundary
        # directly: midpoint verification passes, but the signed policy expires
        # before the authenticated clock interval's latest possible instant.
        policy_bytes, root_public_key = signed_v3_policy(
            self.receipt_public_key,
            expires_at_utc="2026-11-23T04:00:00.500Z",
            additional_issuer_keys=(self.clock_policy_key_entry(),),
        )
        snapshot = self.with_signed_sample(
            replace(
                self.snapshot,
                root_public_key_bytes=root_public_key,
                trusted_time_latest_utc=NOW - timedelta(seconds=3),
                clock_uncertainty_ms=1000,
                maximum_clock_uncertainty_ms=1000,
            )
        )
        provider = SyntheticTrustProvider(snapshot)
        commit = provider.compare_and_advance(
            expected_state_generation=snapshot.state_generation,
            expected_trust_configuration_sha256=_trust_configuration_sha256(snapshot),
            expected_clock_sample_sha256=_clock_sample_sha256(snapshot),
            policy_domain=CLASSIC_POLICY_DOMAIN,
            root_key_id=snapshot.root_key_id,
            root_generation=snapshot.root_generation,
            policy_sequence=POLICY_SEQUENCE,
            policy_envelope_sha256=hashlib.sha256(policy_bytes).hexdigest(),
            raw_policy_envelope_bytes=policy_bytes,
            raw_receipt_bytes=self.receipt_bytes,
            expected_external_evidence_watermark_sha256=(
                _accepted_external_evidence_watermark_sha256(None)
            ),
        )

        self.assertIs(commit.outcome, TrustStateOutcome.CONFLICT)
        self.assertEqual(provider.snapshot, snapshot)
        self.assertEqual(provider.snapshot.state_generation, snapshot.state_generation)
        self.assertEqual(
            provider.snapshot.accepted_policy_sequence,
            snapshot.accepted_policy_sequence,
        )
        self.assertEqual(
            provider.snapshot.trusted_time_latest_utc,
            snapshot.trusted_time_latest_utc,
        )
        self.assertIsNone(provider.snapshot.accepted_external_evidence_watermark)
        self.assertEqual(provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(provider.consumed_timestamp_nonce_values, set())


    def test_provider_cas_accepts_nonrevoked_historical_receipt_key_after_rollover(self):
        # The receipt was signed at 03:05Z with a key authorized through 03:06Z.
        # Verification happens five days later under a still-valid root policy.
        # The root receipt verifier intentionally evaluates this key at signed_at,
        # not at the later verification time, to preserve authorized rollover.
        verification_time = NOW + timedelta(days=5)
        policy_bytes, root_public_key = signed_v3_policy(
            self.receipt_public_key,
            issuer_key_valid_until_utc="2026-11-23T03:06:00Z",
            additional_issuer_keys=(self.clock_policy_key_entry(),),
        )
        snapshot = self.with_signed_sample(
            replace(
                self.snapshot,
                root_public_key_bytes=root_public_key,
                trusted_time_utc=verification_time,
                trusted_time_latest_utc=verification_time - timedelta(seconds=1),
                clock_sample_valid_until_utc=verification_time + timedelta(seconds=60),
            )
        )
        verified_policy = verify_signed_trust_policy_v3(
            policy_bytes,
            pinned_root_public_key_bytes=root_public_key,
            expected_root_key_id=ROOT_KEY_ID,
            expected_policy_domain=CLASSIC_POLICY_DOMAIN,
            minimum_policy_sequence=snapshot.minimum_policy_sequence,
            verification_time=verification_time,
        )
        verified_receipt = verify_receipt_attestation(
            self.receipt_bytes,
            verified_policy.policy,
            verification_time=verification_time,
        )
        self.assertEqual(verified_receipt.verified_key_id, "verifier-key-1")

        provider = SyntheticTrustProvider(snapshot)
        commit = provider.compare_and_advance(
            expected_state_generation=snapshot.state_generation,
            expected_trust_configuration_sha256=_trust_configuration_sha256(snapshot),
            expected_clock_sample_sha256=_clock_sample_sha256(snapshot),
            policy_domain=CLASSIC_POLICY_DOMAIN,
            root_key_id=snapshot.root_key_id,
            root_generation=snapshot.root_generation,
            policy_sequence=verified_policy.policy_sequence,
            policy_envelope_sha256=verified_policy.envelope_sha256,
            raw_policy_envelope_bytes=policy_bytes,
            raw_receipt_bytes=self.receipt_bytes,
            expected_external_evidence_watermark_sha256=(
                _accepted_external_evidence_watermark_sha256(None)
            ),
        )

        self.assertIs(commit.outcome, TrustStateOutcome.ADVANCED)
        self.assertEqual(provider.snapshot.state_generation, snapshot.state_generation + 1)
        self.assertEqual(provider.snapshot.accepted_policy_sequence, verified_policy.policy_sequence)
        self.assertEqual(provider.snapshot.trusted_time_latest_utc, verification_time)
        self.assertEqual(
            commit.receipt_sha256,
            hashlib.sha256(self.receipt_bytes).hexdigest(),
        )
        self.assertEqual(provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(provider.consumed_timestamp_nonce_values, set())

if __name__ == "__main__":
    unittest.main()
