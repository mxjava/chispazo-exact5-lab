from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "V265_MAINTENANCE_CALIBRATION_PUBLIC_SEARCH_20261129.md"


def test_public_procurement_search_is_bounded_and_not_overclaimed():
    text = REPORT.read_text(encoding="utf-8")
    assert "bounded negative search" in text
    assert "not a complete audit" in text
    assert "No new primary maintenance or calibration record was obtained." in text
    assert "does not establish absence of maintenance" in text
    assert "2025 acquisition of maple-wood balls for traditional draws" in text
    assert "contract 058-2024" in text
    assert "No procurement document bytes were downloaded" in text
