"""Strict, non-predictive intake validation for Exact5 participation-count archives.

The accepted CSV is a normalized research overlay: one row per five-number
combination per draw, with an explicit count of EXACT5_LINE units. It is not
the source operator's presumed native schema. The validator checks structure
and chronology only; it cannot authenticate source completeness or custody.
"""
from __future__ import annotations

import csv
import hashlib
import re
from collections import defaultdict
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path
from typing import Any, Iterable, Mapping
from zoneinfo import ZoneInfo

UNIVERSE_SIZE = 98_280
NUMBER_MIN = 1
NUMBER_MAX = 28
DRAW_SIZE = 5
MODALITIES = {"CLASSIC", "TRES"}
COUNT_UNIT = "EXACT5_LINE"
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
DRAW_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
COMBINATION_RE = re.compile(r"[0-9]{2}-[0-9]{2}-[0-9]{2}-[0-9]{2}-[0-9]{2}\Z")
DIGITS_RE = re.compile(r"[0-9]+\Z")
DRAW_TIMEZONE = ZoneInfo("America/Mexico_City")

REQUIRED_COLUMNS = (
    "contest_id",
    "draw_date",
    "modality",
    "sales_closed_at",
    "archive_created_at",
    "draw_at",
    "combination",
    "participation_count",
    "count_unit",
    "archive_sha256",
    "source_record_ref",
)


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _timestamp(value: Any, field: str) -> datetime:
    raw = _text(value)
    if not raw:
        raise ValueError(f"{field}_missing")
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field}_invalid_iso8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}_timezone_required")
    return parsed.astimezone(timezone.utc)


def _date(value: Any) -> str:
    raw = _text(value)
    if not DRAW_DATE_RE.fullmatch(raw):
        raise ValueError("draw_date_must_be_yyyy_mm_dd")
    try:
        datetime.strptime(raw, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError("draw_date_invalid_calendar_date") from exc
    return raw


def _count(value: Any) -> int:
    raw = _text(value)
    if not DIGITS_RE.fullmatch(raw):
        raise ValueError("participation_count_must_be_nonnegative_integer")
    return int(raw)


def _combination(value: Any) -> tuple[int, int, int, int, int]:
    raw = _text(value)
    if not COMBINATION_RE.fullmatch(raw):
        raise ValueError("combination_must_use_five_zero_padded_numbers")
    values = tuple(int(part) for part in raw.split("-"))
    if any(number < NUMBER_MIN or number > NUMBER_MAX for number in values):
        raise ValueError("combination_number_out_of_range")
    if tuple(sorted(values)) != values:
        raise ValueError("combination_must_be_sorted")
    if len(set(values)) != DRAW_SIZE:
        raise ValueError("combination_numbers_must_be_distinct")
    return values


def validate_participation_rows(rows: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Validate normalized participation rows, keeping missing rows distinct from zeros."""
    materialized = list(rows)
    if not materialized:
        return {
            "status": "EMPTY",
            "draw_count": 0,
            "row_count": 0,
            "usable_draws": [],
            "draws": [],
            "quarantined": {},
            "scope_warning": (
                "Empty input is not evidence of zero participation; no draw is validated."
            ),
        }

    missing = sorted(set(REQUIRED_COLUMNS) - set(materialized[0].keys()))
    if missing:
        raise ValueError("missing required columns: " + ", ".join(missing))

    groups: dict[str, dict[str, Any]] = {}
    invalid_rows: dict[str, list[str]] = {}

    for line_number, raw in enumerate(materialized, start=2):
        row = dict(raw)
        contest_id = _text(row.get("contest_id"))
        modality = _text(row.get("modality"))
        if not contest_id:
            invalid_rows[f"row:{line_number}"] = ["Q_DRAW_ID"]
            continue

        group_key = f"{modality}|{contest_id}"
        if groups and group_key not in groups:
            raise ValueError(
                "one_contest_and_modality_per_intake_file_required"
            )
        group = groups.setdefault(
            group_key,
            {
                "contest_id": contest_id,
                "modality": modality,
                "rows": 0,
                "counts": [],
                "combinations": set(),
                "source_refs": set(),
                "source_hashes": set(),
                "metadata": defaultdict(set),
                "errors": set(),
            },
        )
        group["rows"] += 1
        errors = group["errors"]

        if modality not in MODALITIES:
            errors.add("Q_MODALITY")

        try:
            draw_date = _date(row.get("draw_date"))
        except ValueError:
            errors.add("Q_DRAW_DATE")
            draw_date = ""

        parsed_times: dict[str, datetime] = {}
        for field in ("sales_closed_at", "archive_created_at", "draw_at"):
            try:
                parsed_times[field] = _timestamp(row.get(field), field)
            except ValueError:
                errors.add("Q_CHRONOLOGY")

        if len(parsed_times) == 3:
            close = parsed_times["sales_closed_at"]
            created = parsed_times["archive_created_at"]
            draw = parsed_times["draw_at"]
            if not (close <= created < draw):
                errors.add("Q_CHRONOLOGY")
            if draw_date and draw.astimezone(DRAW_TIMEZONE).date().isoformat() != draw_date:
                errors.add("Q_DRAW_DATE")

        archive_hash = _text(row.get("archive_sha256"))
        if not HEX64.fullmatch(archive_hash):
            errors.add("Q_ARCHIVE_HASH")
        else:
            group["source_hashes"].add(archive_hash)

        source_ref = _text(row.get("source_record_ref"))
        if not source_ref:
            errors.add("Q_SOURCE_REFERENCE")
        elif source_ref in group["source_refs"]:
            errors.add("Q_DUPLICATE_SOURCE_REFERENCE")
        else:
            group["source_refs"].add(source_ref)

        if _text(row.get("count_unit")) != COUNT_UNIT:
            errors.add("Q_COUNT_UNIT")

        try:
            count = _count(row.get("participation_count"))
            group["counts"].append(count)
        except ValueError:
            errors.add("Q_COUNT")

        try:
            combination = _combination(row.get("combination"))
            if combination in group["combinations"]:
                errors.add("Q_DUPLICATE_COMBINATION")
            else:
                group["combinations"].add(combination)
        except ValueError:
            errors.add("Q_COMBINATION")

        for field, value in (
            ("draw_date", draw_date),
            ("sales_closed_at", _text(row.get("sales_closed_at"))),
            ("archive_created_at", _text(row.get("archive_created_at"))),
            ("draw_at", _text(row.get("draw_at"))),
            ("archive_sha256", archive_hash),
            ("count_unit", _text(row.get("count_unit"))),
        ):
            group["metadata"][field].add(value)

    expected_combinations = set(combinations(
        range(NUMBER_MIN, NUMBER_MAX + 1), DRAW_SIZE
    ))
    quarantined: dict[str, list[str]] = dict(invalid_rows)
    usable_draws: list[dict[str, str]] = []
    summaries: list[dict[str, Any]] = []

    for group_key, group in sorted(groups.items()):
        errors = group["errors"]
        if len(group["metadata"]["draw_date"]) != 1:
            errors.add("Q_METADATA_CONFLICT")
        for field in ("sales_closed_at", "archive_created_at", "draw_at", "archive_sha256", "count_unit"):
            if len(group["metadata"][field]) != 1:
                errors.add("Q_METADATA_CONFLICT")

        if group["rows"] != UNIVERSE_SIZE or group["combinations"] != expected_combinations:
            errors.add("Q_INCOMPLETE_UNIVERSE")
        if len(group["combinations"]) != group["rows"]:
            errors.add("Q_DUPLICATE_COMBINATION")

        valid_counts = group["counts"]
        if len(valid_counts) != group["rows"]:
            errors.add("Q_COUNT")

        summary = {
            "contest_id": group["contest_id"],
            "modality": group["modality"],
            "row_count": group["rows"],
            "unique_combinations": len(group["combinations"]),
            "explicit_zero_combinations": sum(value == 0 for value in valid_counts),
            "positive_combinations": sum(value > 0 for value in valid_counts),
            "total_exact5_line_participations": sum(valid_counts),
            "source_archive_count": len(group["source_hashes"]),
            "status": "QUARANTINED" if errors else "STRUCTURE_VALID_UNAUTHENTICATED",
        }
        if valid_counts:
            summary["minimum_count"] = min(valid_counts)
            summary["maximum_count"] = max(valid_counts)
        summaries.append(summary)

        if errors:
            quarantined[group_key] = sorted(errors)
        else:
            draw_date = next(iter(group["metadata"]["draw_date"]))
            usable_draws.append({
                "contest_id": group["contest_id"],
                "modality": group["modality"],
                "draw_date": draw_date,
            })

    if invalid_rows and not groups:
        status = "QUARANTINED"
    elif quarantined:
        status = "VALIDATED_WITH_QUARANTINE"
    else:
        status = "STRUCTURE_VALID_UNAUTHENTICATED"

    return {
        "status": status,
        "draw_count": len(groups),
        "row_count": len(materialized),
        "usable_draws": usable_draws,
        "draws": summaries,
        "quarantined": quarantined,
        "scope_warning": (
            "Structural validation only. It does not authenticate archive origin, "
            "upstream completeness, signature, timestamp, custody or the meaning of "
            "EXACT5_LINE. Never treat omitted combinations as zero. Ticket counts or "
            "unexpanded multiple plays are not accepted as combination counts."
        ),
    }


def file_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_participation_csv(path: str | Path) -> dict[str, Any]:
    """Validate a normalized UTF-8 CSV read-only and fingerprint that intake file."""
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise ValueError("CSV has no header")
        missing = sorted(set(REQUIRED_COLUMNS) - set(reader.fieldnames))
        if missing:
            raise ValueError("missing required columns: " + ", ".join(missing))
        report = validate_participation_rows(reader)
    report["intake_csv_sha256"] = file_sha256(file_path)
    return report
