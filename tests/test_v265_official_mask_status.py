import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "reports" / "V265_OFFICIAL_MASK_STATUS_20261128.json"


def test_official_mask_snapshot_explicitly_separates_modalities():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert data["draws"] == [
        {
            "contest": 12401,
            "modality": "Chispazo De las Tres",
            "scheduled_slot_local": "15:00",
            "winning_numbers": [7, 9, 11, 15, 25],
            "modality_source": "explicit heading in official daily mask PDF",
            "time_source": "official Chispazo product page schedule",
            "actual_execution_timestamp_obtained": False,
        },
        {
            "contest": 12402,
            "modality": "Chispazo Clásico",
            "scheduled_slot_local": "21:00",
            "winning_numbers": [3, 7, 9, 10, 21],
            "modality_source": "explicit heading in official daily mask PDF",
            "time_source": "official Chispazo product page schedule",
            "actual_execution_timestamp_obtained": False,
        },
    ]


def test_no_source_hash_or_primary_record_is_claimed_without_bytes():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert all(source["raw_bytes_obtained"] is False for source in data["sources"])
    assert all(source["sha256"] is None for source in data["sources"])
    assert data["chain_of_custody"]["original_binary_capture"] is False
    assert data["chain_of_custody"]["sha256_calculated_over_source_bytes"] is False
    assert not any(data["physical_records"].values())
    assert data["access_request"]["submitted"] is False


def test_v265_and_project_gates_remain_fail_closed():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    v265 = data["v265_review"]
    assert v265["actionable_for_betting"] is False
    assert v265["per_sphere_weights_ingested"] is False
    assert v265["rfid_tag_to_number_mapping_ingested"] is False
    assert v265["extraction_order_ingested"] is False
    assert v265["per_ball_extraction_timestamps_ingested"] is False
    assert v265["new_mask_supports_physical_evaluation"] is False
    assert data["analysis"]["oos_gate_passed"] is False
    assert data["analysis"]["multiplicity_gate_passed"] is False
    assert data["analysis"]["anytime_evalue_gate_passed"] is False
    assert data["production_status"] == "BLOCKED / RESEARCH_ONLY_NO_EDGE"


def test_livestream_channel_conflict_is_not_resolved_by_assumption():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    evidence = data["livestream_channel_evidence"]
    assert evidence["status"] == "CONFLICTING_OFFICIAL_CHANNEL_STATEMENTS"
    assert "Facebook" in evidence["notice_2026_11_17"]["statement"]
    assert "YouTube" in evidence["later_mask_2026_11_28"]["statement"]
    assert "Do not claim Facebook-only exclusivity" in evidence["interpretation"]


def test_public_url_is_not_mislabeled_as_a_download():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    by_title = {source["title"]: source for source in data["sources"]}
    assert by_title["Chispazo — producto y horarios"]["public_url_available"] is True
    assert by_title["Chispazo — producto y horarios"]["direct_download_url_available"] is False
    assert by_title["Resultados 2026-11-28 — mascarilla diaria"]["source_format"] == "pdf"
    assert by_title["Resultados 2026-11-28 — mascarilla diaria"]["direct_download_url_available"] is True
