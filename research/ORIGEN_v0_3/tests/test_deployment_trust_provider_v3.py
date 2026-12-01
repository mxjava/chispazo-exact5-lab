"""Contract regressions for receipt-inclusive V3 provider CAS."""
from __future__ import annotations

import base64
import dataclasses
import hashlib
import unittest
from dataclasses import replace
from datetime import datetime, timezone, timedelta
from typing import get_args, get_type_hints
from unittest.mock import patch

from origen.deployment_trust_provider_v1 import (
    CLASSIC_POLICY_DOMAIN,
    DeploymentTrustProvider,
    ExternalEvidenceAdvanceV3,
    ExternalEvidenceWatermarkV1,
    TrustStateOutcome,
    _accepted_external_evidence_watermark_sha256,
    _clock_sample_sha256,
    _trust_configuration_sha256,
    issue_timestamp_nonce_challenge,
    _external_evidence_advance_copy,
    _inspect_receipt_with_deployment_trust_provider_snapshot,
)
from origen.timestamp_nonce_challenge_v1 import (
    TimestampNonceChallengeV1,
    copy_timestamp_nonce_challenge,
    timestamp_nonce_challenge_sha256,
)
import test_deployment_trust_provider_v1 as _provider_tests
import test_transparency_ledger_receipt_timestamp_append_v3 as _v3_tests


def _v3_advance(fixture, *, nested_nonce=803, receipt_nonce=804):
    value = object.__new__(ExternalEvidenceAdvanceV3)
    object.__setattr__(value, "raw_policy_envelope_bytes", fixture.policy_bytes)
    object.__setattr__(value, "raw_receipt_bytes", fixture.receipt_bytes)
    object.__setattr__(value, "nested_signature_bundle_timestamp_nonce", nested_nonce)
    object.__setattr__(value, "receipt_timestamp_nonce", receipt_nonce)
    return value


def _challenge(snapshot, *, nested_nonce=803, receipt_nonce=804):
    return TimestampNonceChallengeV1(
        challenge_id="synthetic-v3-provider-challenge",
        policy_domain=CLASSIC_POLICY_DOMAIN,
        state_backend_id=snapshot.state_backend_id,
        policy_timestamp_nonce=801,
        custody_timestamp_nonce=802,
        state_generation=snapshot.state_generation,
        root_generation=snapshot.root_generation,
        physical_trust_context_generation=snapshot.physical_trust_context_generation,
        physical_trust_context_sha256=snapshot.physical_trust_context_sha256,
        issued_at_utc=_provider_tests.NOW.replace(microsecond=0) - timedelta(seconds=1),
        expires_at_utc=_provider_tests.NOW.replace(microsecond=0) + timedelta(seconds=10),
        nested_signature_bundle_timestamp_nonce=nested_nonce,
        receipt_timestamp_nonce=receipt_nonce,
    )


def _complete_v3_advance(fixture):
    case = _v3_tests.build_append_case()
    kwargs = case["kwargs"]
    old_ledger = case["old_ledger"]
    receipt_token_der, _ = _v3_tests._token(
        data=kwargs["raw_receipt_timestamp_bundle_bytes"],
        nonce=kwargs["expected_receipt_nonce"],
        gen_time=_v3_tests.PRE_CLOSE,
        accuracy={"millis": 250},
    )
    receipt_entry = dict(case["receipt_entry"])
    receipt_entry["receipt_timestamp_token_sha256"] = _v3_tests.sha(receipt_token_der)
    receipt_entry_bytes = _v3_tests.canonical(receipt_entry)

    parent_leaves = list(old_ledger["leaves"])
    parent_leaves[1] = case["parent_entry_bytes"]
    new_leaves = [*parent_leaves, receipt_entry_bytes]
    new_checkpoint, new_checkpoint_bytes = _v3_tests.signed_checkpoint(
        old_ledger["log_private"],
        new_leaves,
        issued_at="2026-11-23T03:20:00Z",
    )
    leaf_index = len(parent_leaves)
    receipt_proof = {
        "schema_version": _v3_tests.PROOF_SCHEMA,
        "ledger_id": case["parent_entry"]["ledger_id"],
        "entry_id": receipt_entry["entry_id"],
        "log_id": kwargs["expected_log_id"],
        "leaf_index": leaf_index,
        "checkpoint_sha256": _v3_tests.sha(new_checkpoint_bytes),
        "audit_path_b64": [
            base64.b64encode(node).decode("ascii")
            for node in _v3_tests.inclusion_path(leaf_index, new_leaves)
        ],
    }
    receipt_proof_bytes = _v3_tests.canonical(receipt_proof)
    consistency = {
        "schema_version": _v3_tests.CONSISTENCY_PROOF_SCHEMA,
        "log_id": kwargs["expected_log_id"],
        "old_checkpoint_sha256": _v3_tests.sha(case["parent_checkpoint_bytes"]),
        "new_checkpoint_sha256": _v3_tests.sha(new_checkpoint_bytes),
        "old_tree_size": len(parent_leaves),
        "new_tree_size": len(new_leaves),
        "consistency_path_b64": [
            base64.b64encode(node).decode("ascii")
            for node in _v3_tests.consistency_path(len(parent_leaves), new_leaves, True)
        ],
    }
    consistency_bytes = _v3_tests.canonical(consistency)

    artifacts = tuple(sorted(kwargs["artifact_bytes_by_sha256"].items()))
    signatures = tuple(sorted(kwargs["signature_bytes_by_sha256"].items()))
    registry_bytes = b"{}"
    receipt_bytes = kwargs["original_receipt_bytes"]
    policy_bytes = kwargs["signed_policy_envelope_bytes"]
    nested_token = kwargs["nested_timestamp_token_der"]
    return ExternalEvidenceAdvanceV3(
        policy_domain=CLASSIC_POLICY_DOMAIN,
        state_backend_id="synthetic-cas-store",
        log_id=kwargs["expected_log_id"],
        log_key_id=kwargs["expected_log_key_id"],
        log_public_key_sha256=_v3_tests.sha(kwargs["pinned_log_public_key_bytes"]),
        old_tree_size=len(parent_leaves),
        old_root_sha256=case["parent_checkpoint"]["root_hash"],
        old_checkpoint_sha256=_v3_tests.sha(case["parent_checkpoint_bytes"]),
        new_tree_size=new_checkpoint["tree_size"],
        new_root_sha256=new_checkpoint["root_hash"],
        new_checkpoint_sha256=_v3_tests.sha(new_checkpoint_bytes),
        registry_id="synthetic-registry",
        registry_root_key_id="synthetic-registry-root",
        registry_root_public_key_sha256="d" * 64,
        registry_sequence=1,
        registry_sha256=_v3_tests.sha(registry_bytes),
        raw_manifest_bytes=kwargs["raw_manifest_bytes"],
        raw_ledger_entry_bytes=case["parent_entry_bytes"],
        raw_inclusion_proof_bytes=case["parent_proof_bytes"],
        raw_old_checkpoint_bytes=case["parent_checkpoint_bytes"],
        raw_new_checkpoint_bytes=new_checkpoint_bytes,
        raw_consistency_proof_bytes=consistency_bytes,
        raw_registry_bytes=registry_bytes,
        raw_witness_statement_bytes=(b"witness-statement-1", b"witness-statement-2"),
        receipt_sha256=_v3_tests.sha(receipt_bytes),
        policy_envelope_sha256=_v3_tests.sha(policy_bytes),
        raw_receipt_bytes=receipt_bytes,
        raw_policy_envelope_bytes=policy_bytes,
        raw_custody_record_bytes=b"synthetic-custody-record",
        raw_portfolio_bytes=b"synthetic-portfolio",
        raw_custody_signature_bytes=b"synthetic-custody-signature",
        custodian_key_id="synthetic-custodian-key",
        raw_timestamp_token_der=nested_token,
        raw_policy_timestamp_token_der=nested_token,
        raw_artifact_bytes_by_sha256=artifacts,
        raw_signature_bytes_by_sha256=signatures,
        raw_timestamp_bundle_bytes=kwargs["raw_timestamp_bundle_bytes"],
        raw_nested_signature_bundle_timestamp_token_der=nested_token,
        nested_signature_bundle_timestamp_nonce=kwargs["expected_nested_nonce"],
        raw_receipt_timestamp_bundle_bytes=kwargs["raw_receipt_timestamp_bundle_bytes"],
        raw_receipt_timestamp_token_der=receipt_token_der,
        raw_receipt_ledger_entry_bytes=receipt_entry_bytes,
        raw_receipt_inclusion_proof_bytes=receipt_proof_bytes,
        receipt_timestamp_nonce=kwargs["expected_receipt_nonce"],
    )


class DeploymentTrustProviderV3ContractTests(unittest.TestCase):
    def setUp(self):
        self.fixture = _provider_tests.TestDeploymentTrustProviderV1()
        self.fixture.setUp()
        base = replace(
            self.fixture.snapshot,
            physical_trust_context_generation=1,
            physical_trust_context_sha256="c" * 64,
        )
        self.snapshot = self.fixture.with_signed_sample(base)
        self.provider = self.fixture.provider
        self.provider.snapshot = self.snapshot

    def test_v3_copy_binds_real_der_tokens_and_exact_receipt_append_bytes(self):
        advance = _complete_v3_advance(self.fixture)
        copied = _external_evidence_advance_copy(advance)
        self.assertIs(type(copied), ExternalEvidenceAdvanceV3)
        self.assertEqual(copied.raw_receipt_timestamp_bundle_bytes, advance.raw_receipt_timestamp_bundle_bytes)
        self.assertEqual(copied.raw_receipt_timestamp_token_der, advance.raw_receipt_timestamp_token_der)

    def test_v3_copy_rejects_mutated_receipt_inclusive_sidecar_before_cas(self):
        advance = _complete_v3_advance(self.fixture)
        tampered = dataclasses.replace(
            advance,
            raw_receipt_timestamp_bundle_bytes=advance.raw_receipt_timestamp_bundle_bytes + b" ",
        )
        with self.assertRaisesRegex(ValueError, "V3 receipt timestamp bundle does not equal the canonical exact receipt-inclusive sidecar"):
            _external_evidence_advance_copy(tampered)

    def test_v3_advance_carries_every_receipt_append_byte_string(self):
        names = {field.name for field in dataclasses.fields(ExternalEvidenceAdvanceV3)}
        self.assertTrue(
            {
                "raw_receipt_timestamp_bundle_bytes",
                "raw_receipt_timestamp_token_der",
                "raw_receipt_ledger_entry_bytes",
                "raw_receipt_inclusion_proof_bytes",
                "receipt_timestamp_nonce",
            }.issubset(names)
        )

    def test_provider_cas_type_contract_includes_v3_exact_advance(self):
        annotation = get_type_hints(DeploymentTrustProvider.compare_and_advance)[
            "external_evidence_advance"
        ]
        self.assertIn(ExternalEvidenceAdvanceV3, get_args(annotation))

    def test_challenge_copies_and_hashes_distinct_receipt_timestamp_nonce(self):
        challenge = _challenge(self.snapshot)
        copied = copy_timestamp_nonce_challenge(challenge)
        self.assertEqual(copied.receipt_timestamp_nonce, 804)
        self.assertEqual(
            timestamp_nonce_challenge_sha256(copied),
            timestamp_nonce_challenge_sha256(challenge),
        )

    def test_challenge_rejects_receipt_nonce_reuse_with_nested_nonce(self):
        with self.assertRaisesRegex(ValueError, "all present timestamp challenge nonces must be distinct"):
            _challenge(self.snapshot, nested_nonce=813, receipt_nonce=813)

    def test_public_provider_challenge_issues_four_distinct_nonces_for_v3(self):
        with patch(
            "origen.deployment_trust_provider_bootstrap._load_deployment_trust_provider",
            return_value=self.provider,
        ):
            challenge = issue_timestamp_nonce_challenge(
                include_nested_signature_bundle_timestamp_nonce=True,
                include_receipt_timestamp_nonce=True,
            )
        values = {
            challenge.policy_timestamp_nonce,
            challenge.custody_timestamp_nonce,
            challenge.nested_signature_bundle_timestamp_nonce,
            challenge.receipt_timestamp_nonce,
        }
        self.assertEqual(len(values), 4)
        self.assertNotIn(None, values)
        self.assertEqual(challenge, self.provider.pending_timestamp_nonce_challenge)

    def test_v3_receipt_nonce_mismatch_rejects_before_provider_cas_without_side_effects(self):
        challenge = _challenge(self.snapshot, nested_nonce=823, receipt_nonce=824)
        self.provider.pending_timestamp_nonce_challenge = challenge
        advance = _v3_advance(self.fixture, nested_nonce=823, receipt_nonce=825)
        commit_calls = []
        self.provider.compare_and_advance = lambda **kwargs: commit_calls.append(kwargs)

        with (
            patch(
                "origen.deployment_trust_provider_v1._external_evidence_advance_copy",
                return_value=advance,
            ),
            patch(
                "origen.deployment_trust_provider_v1._validated_external_evidence_watermark",
                return_value=None,
            ),
            self.assertRaisesRegex(ValueError, "V2/V3 timestamp nonce or provider challenge binding is invalid"),
        ):
            _inspect_receipt_with_deployment_trust_provider_snapshot(
                self.fixture.receipt_bytes,
                self.fixture.policy_bytes,
                provider=self.provider,
                provider_snapshot=self.snapshot,
                external_evidence_advance=advance,
            )

        self.assertEqual(commit_calls, [])
        self.assertEqual(self.provider.snapshot.state_generation, self.snapshot.state_generation)
        self.assertEqual(self.provider.consumed_timestamp_nonce_challenge_ids, set())
        self.assertEqual(self.provider.consumed_timestamp_nonce_values, set())

    def test_v3_provider_cas_consumes_all_four_nonces_atomically(self):
        challenge = _challenge(self.snapshot, nested_nonce=833, receipt_nonce=834)
        self.provider.pending_timestamp_nonce_challenge = challenge
        advance = _v3_advance(self.fixture, nested_nonce=833, receipt_nonce=834)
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
            "test_deployment_trust_provider_v1._validated_external_evidence_watermark",
            return_value=next_watermark,
        ):
            result = self.provider.compare_and_advance(
                expected_state_generation=self.snapshot.state_generation,
                expected_trust_configuration_sha256=_trust_configuration_sha256(self.snapshot),
                expected_clock_sample_sha256=_clock_sample_sha256(self.snapshot),
                policy_domain=CLASSIC_POLICY_DOMAIN,
                root_key_id=self.snapshot.root_key_id,
                root_generation=self.snapshot.root_generation,
                policy_sequence=_provider_tests.POLICY_SEQUENCE,
                policy_envelope_sha256=hashlib.sha256(self.fixture.policy_bytes).hexdigest(),
                raw_policy_envelope_bytes=self.fixture.policy_bytes,
                raw_receipt_bytes=self.fixture.receipt_bytes,
                expected_external_evidence_watermark_sha256=(
                    _accepted_external_evidence_watermark_sha256(None)
                ),
                external_evidence_advance=advance,
                timestamp_nonce_challenge_id=challenge.challenge_id,
                timestamp_nonce_challenge_sha256=_provider_tests.compute_timestamp_nonce_challenge_sha256(
                    challenge
                ),
            )

        self.assertIs(result.outcome, TrustStateOutcome.ADVANCED)
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_challenge_ids,
            {challenge.challenge_id},
        )
        self.assertEqual(
            self.provider.consumed_timestamp_nonce_values,
            {831, 832, 833, 834},
        )
        self.assertEqual(self.provider.snapshot.state_generation, self.snapshot.state_generation + 1)


if __name__ == "__main__":
    unittest.main()
