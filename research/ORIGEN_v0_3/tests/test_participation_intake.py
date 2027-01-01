from __future__ import annotations

import csv
import tempfile
import unittest
from itertools import combinations
from pathlib import Path

from origen.participation_intake import (
    COUNT_UNIT,
    REQUIRED_COLUMNS,
    UNIVERSE_SIZE,
    file_sha256,
    validate_participation_csv,
    validate_participation_rows,
)

ARCHIVE_HASH = "a" * 64


def make_row(outcome=(1, 2, 3, 4, 5), count="0", ref="row-1", **overrides):
    row = {
        "contest_id": "13000",
        "draw_date": "2026-11-20",
        "modality": "CLASSIC",
        "sales_closed_at": "2026-11-20T19:00:00-06:00",
        "archive_created_at": "2026-11-20T19:00:01-06:00",
        "draw_at": "2026-11-20T21:00:00-06:00",
        "combination": "-".join(f"{number:02d}" for number in outcome),
        "participation_count": count,
        "count_unit": COUNT_UNIT,
        "archive_sha256": ARCHIVE_HASH,
        "source_record_ref": ref,
    }
    row.update(overrides)
    return row


def make_complete_draw():
    rows = []
    for index, outcome in enumerate(combinations(range(1, 29), 5)):
        count = "7" if index == 0 else "0"
        rows.append(make_row(outcome=outcome, count=count, ref=f"row-{index:06d}"))
    return rows


class ParticipationIntakeTests(unittest.TestCase):
    def test_empty_input_is_not_zero_participation(self):
        report = validate_participation_rows([])
        self.assertEqual(report["status"], "EMPTY")
        self.assertEqual(report["usable_draws"], [])

    def test_complete_universe_requires_explicit_zeros_and_is_structurally_valid(self):
        rows = make_complete_draw()
        self.assertEqual(len(rows), UNIVERSE_SIZE)
        report = validate_participation_rows(rows)
        self.assertEqual(report["status"], "STRUCTURE_VALID_UNAUTHENTICATED")
        self.assertEqual(report["usable_draws"], [{
            "contest_id": "13000",
            "modality": "CLASSIC",
            "draw_date": "2026-11-20",
        }])
        summary = report["draws"][0]
        self.assertEqual(summary["unique_combinations"], UNIVERSE_SIZE)
        self.assertEqual(summary["explicit_zero_combinations"], UNIVERSE_SIZE - 1)
        self.assertEqual(summary["total_exact5_line_participations"], 7)
        self.assertEqual(summary["maximum_count"], 7)
        self.assertEqual(report["quarantined"], {})

    def test_omitted_zero_combination_is_incomplete_not_imputed(self):
        report = validate_participation_rows([make_row()])
        self.assertIn("Q_INCOMPLETE_UNIVERSE", report["quarantined"]["CLASSIC|13000"])
        self.assertEqual(report["usable_draws"], [])

    def test_duplicate_combination_is_quarantined(self):
        rows = [
            make_row((1, 2, 3, 4, 5), ref="row-1"),
            make_row((1, 2, 3, 4, 5), ref="row-2"),
        ]
        report = validate_participation_rows(rows)
        labels = report["quarantined"]["CLASSIC|13000"]
        self.assertIn("Q_DUPLICATE_COMBINATION", labels)
        self.assertIn("Q_INCOMPLETE_UNIVERSE", labels)

    def test_ticket_count_is_not_accepted_as_exact5_line_count(self):
        report = validate_participation_rows([make_row(count_unit="TICKET_COUNT")])
        self.assertIn("Q_COUNT_UNIT", report["quarantined"]["CLASSIC|13000"])

    def test_negative_or_fractional_counts_are_quarantined(self):
        for raw_count in ("-1", "1.5", "", "nan"):
            with self.subTest(count=raw_count):
                report = validate_participation_rows([make_row(count=raw_count)])
                self.assertIn("Q_COUNT", report["quarantined"]["CLASSIC|13000"])

    def test_noncanonical_modality_is_quarantined(self):
        report = validate_participation_rows([
            make_row(modality="CHISPAZO_DE_LAS_TRES")
        ])
        self.assertIn(
            "Q_MODALITY",
            report["quarantined"]["CHISPAZO_DE_LAS_TRES|13000"],
        )

    def test_one_intake_file_cannot_mix_contests_or_modalities(self):
        first = make_row(ref="row-1")
        second = make_row(
            (1, 2, 3, 4, 6),
            ref="row-2",
            contest_id="13001",
        )
        with self.assertRaisesRegex(
            ValueError, "one_contest_and_modality_per_intake_file_required"
        ):
            validate_participation_rows([first, second])

    def test_unicode_numerals_are_not_accepted_as_ascii_counts_or_outcomes(self):
        bad_count = make_row(count="١")
        count_report = validate_participation_rows([bad_count])
        self.assertIn("Q_COUNT", count_report["quarantined"]["CLASSIC|13000"])

        bad_combination = make_row(combination="٠١-02-03-04-05")
        combination_report = validate_participation_rows([bad_combination])
        self.assertIn(
            "Q_COMBINATION",
            combination_report["quarantined"]["CLASSIC|13000"],
        )

    def test_invalid_archive_hash_and_duplicate_source_reference_are_quarantined(self):
        rows = [
            make_row(ref="row-1", archive_sha256="not-a-hash"),
            make_row((1, 2, 3, 4, 6), ref="row-1"),
        ]
        report = validate_participation_rows(rows)
        labels = report["quarantined"]["CLASSIC|13000"]
        self.assertIn("Q_ARCHIVE_HASH", labels)
        self.assertIn("Q_DUPLICATE_SOURCE_REFERENCE", labels)

    def test_archive_must_be_created_after_close_and_before_draw(self):
        report = validate_participation_rows([
            make_row(archive_created_at="2026-11-20T21:00:00-06:00")
        ])
        self.assertIn("Q_CHRONOLOGY", report["quarantined"]["CLASSIC|13000"])

    def test_timezone_offsets_are_required(self):
        report = validate_participation_rows([
            make_row(sales_closed_at="2026-11-20T19:00:00")
        ])
        self.assertIn("Q_CHRONOLOGY", report["quarantined"]["CLASSIC|13000"])

    def test_date_must_match_draw_local_date(self):
        report = validate_participation_rows([
            make_row(draw_date="2026-11-19")
        ])
        self.assertIn("Q_DRAW_DATE", report["quarantined"]["CLASSIC|13000"])

    def test_conflicting_snapshot_metadata_is_quarantined(self):
        first = make_row(ref="row-1")
        second = make_row((1, 2, 3, 4, 6), ref="row-2")
        second["archive_created_at"] = "2026-11-20T19:00:02-06:00"
        report = validate_participation_rows([first, second])
        self.assertIn(
            "Q_METADATA_CONFLICT",
            report["quarantined"]["CLASSIC|13000"],
        )

    def test_csv_intake_is_read_only_and_returns_its_own_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "participations.csv"
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=REQUIRED_COLUMNS)
                writer.writeheader()
                writer.writerow(make_row())
            before = file_sha256(path)
            report = validate_participation_csv(path)
            self.assertEqual(file_sha256(path), before)
            self.assertEqual(report["intake_csv_sha256"], before)
            self.assertIn(
                "Q_INCOMPLETE_UNIVERSE",
                report["quarantined"]["CLASSIC|13000"],
            )

    def test_template_header_matches_validator_contract(self):
        repository_root = Path(__file__).resolve().parents[3]
        template = (
            repository_root
            / "data"
            / "participation-metadata"
            / "PARTICIPATION_ARCHIVE_LONG_FORM_TEMPLATE_V1.csv"
        )
        with template.open("r", encoding="utf-8", newline="") as stream:
            header = next(csv.reader(stream), None)
        self.assertEqual(header, list(REQUIRED_COLUMNS))


if __name__ == "__main__":
    unittest.main()
