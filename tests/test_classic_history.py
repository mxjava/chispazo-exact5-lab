from pathlib import Path

import pandas as pd

from src.validation.classic_history import validate_modality_sidecar


def _inputs(tmp_path: Path):
    history = tmp_path / "history.csv"
    sidecar = tmp_path / "modality.csv"
    pd.DataFrame({
        "CONCURSO": [10, 11, 12],
        "R1": [1, 2, 3], "R2": [4, 5, 6], "R3": [7, 8, 9],
        "R4": [10, 11, 12], "R5": [13, 14, 15],
        "FECHA": ["2026-01-01", "2026-01-01", "2026-01-02"],
    }).to_csv(history, index=False)
    rows = []
    for contest, slot, date in [
        (10, "DE_LAS_TRES", "2026-01-01"),
        (11, "CLASSIC", "2026-01-01"),
        (12, "CLASSIC", "2026-01-02"),
    ]:
        rows.append({
            "CONCURSO": contest, "SLOT": slot, "FECHA": date,
            "SCHEDULED_TIME_LOCAL": "15:00" if slot == "DE_LAS_TRES" else "21:00",
            "SOURCE_URL": "https://example.org/official/result",
            "SOURCE_RECORD_ID": f"official-{contest}",
            "VERIFIED_AT_UTC": "2026-01-03T00:00:00Z",
            "VERIFICATION_STATUS": "VERIFIED",
            "EVIDENCE_SHA256": "a" * 64,
        })
    pd.DataFrame(rows).to_csv(sidecar, index=False)
    return history, sidecar


def _status(report):
    return {item["name"]: item["status"] for item in report["checks"]}


def test_emits_only_explicitly_verified_classic_rows(tmp_path):
    history, sidecar = _inputs(tmp_path)
    report, classic = validate_modality_sidecar(history, sidecar)
    assert report["state"] == "PASS_CLASSIC_VIEW_READY"
    assert classic["CONCURSO"].tolist() == ["11", "12"]
    assert report["de_las_tres_rows"] == 1


def test_missing_contest_mapping_blocks(tmp_path):
    history, sidecar = _inputs(tmp_path)
    pd.read_csv(sidecar).iloc[:2].to_csv(sidecar, index=False)
    report, classic = validate_modality_sidecar(history, sidecar)
    assert report["state"] == "BLOCKED"
    assert classic is None
    assert _status(report)["exact_contest_coverage"] == "FAIL"


def test_unverified_or_unknown_slot_blocks(tmp_path):
    history, sidecar = _inputs(tmp_path)
    df = pd.read_csv(sidecar)
    df.loc[1, "VERIFICATION_STATUS"] = "INFERRED"
    df.loc[2, "SLOT"] = "UNKNOWN"
    df.to_csv(sidecar, index=False)
    report, classic = validate_modality_sidecar(history, sidecar)
    assert report["state"] == "BLOCKED"
    assert classic is None
    assert _status(report)["all_rows_verified"] == "FAIL"
    assert _status(report)["slot_enum"] == "FAIL"


def test_date_mismatch_blocks(tmp_path):
    history, sidecar = _inputs(tmp_path)
    df = pd.read_csv(sidecar)
    df.loc[0, "FECHA"] = "2026-02-01"
    df.to_csv(sidecar, index=False)
    report, classic = validate_modality_sidecar(history, sidecar)
    assert report["state"] == "BLOCKED"
    assert classic is None
    assert _status(report)["date_matches_history"] == "FAIL"


def test_duplicate_mapping_blocks(tmp_path):
    history, sidecar = _inputs(tmp_path)
    df = pd.read_csv(sidecar)
    df.loc[2, "CONCURSO"] = 11
    df.to_csv(sidecar, index=False)
    report, classic = validate_modality_sidecar(history, sidecar)
    assert report["state"] == "BLOCKED"
    assert classic is None
    assert _status(report)["sidecar_contest_unique"] == "FAIL"
