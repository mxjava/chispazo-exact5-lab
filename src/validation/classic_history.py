"""Fail-closed, auditable modality sidecar for Classic-only history views.

The canonical history is never modified. A sidecar must explicitly classify every
contest and carry verifiable provenance before a Classic-only derivative is emitted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

import pandas as pd

REQUIRED = {
    "CONCURSO", "SLOT", "FECHA", "SCHEDULED_TIME_LOCAL", "SOURCE_URL",
    "SOURCE_RECORD_ID", "VERIFIED_AT_UTC", "VERIFICATION_STATUS",
    "EVIDENCE_SHA256",
}
SLOTS = {"CLASSIC", "DE_LAS_TRES"}
SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
TIME_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")


def _check(name: str, passed: bool, detail: str) -> dict[str, Any]:
    return {"name": name, "status": "PASS" if passed else "FAIL", "detail": detail}


def validate_modality_sidecar(history_path: Path, sidecar_path: Path) -> tuple[dict[str, Any], pd.DataFrame | None]:
    checks: list[dict[str, Any]] = []
    try:
        history = pd.read_csv(history_path, dtype=str)
    except Exception as exc:
        return {"state": "BLOCKED", "checks": [_check("history_readable", False, repr(exc))]}, None
    try:
        sidecar = pd.read_csv(sidecar_path, dtype=str).fillna("")
    except Exception as exc:
        return {"state": "BLOCKED", "checks": [_check("sidecar_readable", False, repr(exc))]}, None

    checks.append(_check("history_contest_column", "CONCURSO" in history.columns, "required canonical key CONCURSO"))
    checks.append(_check("history_date_column", "FECHA" in history.columns, "required canonical date FECHA"))
    missing_cols = sorted(REQUIRED - set(sidecar.columns))
    checks.append(_check("sidecar_schema", not missing_cols, f"missing={missing_cols}"))
    if "CONCURSO" not in history.columns or "FECHA" not in history.columns or missing_cols:
        return {"state": "BLOCKED", "checks": checks}, None

    h_ids = pd.to_numeric(history["CONCURSO"], errors="coerce")
    s_ids = pd.to_numeric(sidecar["CONCURSO"], errors="coerce")
    ids_valid = bool(h_ids.notna().all() and s_ids.notna().all() and
                     (h_ids > 0).all() and (s_ids > 0).all() and
                     (h_ids % 1 == 0).all() and (s_ids % 1 == 0).all())
    checks.append(_check("contest_ids_valid", ids_valid, "positive integer contest IDs"))
    if not ids_valid:
        return {"state": "BLOCKED", "checks": checks}, None

    h_keys = h_ids.astype("int64")
    s_keys = s_ids.astype("int64")
    dup_h = int(h_keys.duplicated().sum())
    dup_s = int(s_keys.duplicated().sum())
    checks.append(_check("history_contest_unique", dup_h == 0, f"duplicates={dup_h}"))
    checks.append(_check("sidecar_contest_unique", dup_s == 0, f"duplicates={dup_s}"))
    hset, sset = set(h_keys), set(s_keys)
    missing = sorted(hset - sset)
    extra = sorted(sset - hset)
    checks.append(_check("exact_contest_coverage", not missing and not extra,
                         f"missing={len(missing)}; extra={len(extra)}"))
    if dup_h or dup_s or missing or extra:
        return {"state": "BLOCKED", "checks": checks,
                "missing_contests": missing[:25], "extra_contests": extra[:25]}, None

    sidecar = sidecar.copy()
    sidecar["_contest_key"] = s_keys
    history = history.copy()
    history["_contest_key"] = h_keys
    merged = history.merge(sidecar, on="_contest_key", how="left", suffixes=("", "_SIDE"), validate="one_to_one")

    slot = merged["SLOT"].str.strip().str.upper()
    slot_ok = bool(slot.isin(SLOTS).all())
    checks.append(_check("slot_enum", slot_ok, f"invalid={int((~slot.isin(SLOTS)).sum())}"))
    status = merged["VERIFICATION_STATUS"].str.strip().str.upper()
    status_ok = bool((status == "VERIFIED").all())
    checks.append(_check("all_rows_verified", status_ok, f"unverified={int((status != 'VERIFIED').sum())}"))

    date_hist = pd.to_datetime(merged["FECHA"], errors="coerce").dt.strftime("%Y-%m-%d")
    date_side = pd.to_datetime(merged["FECHA_SIDE"], errors="coerce").dt.strftime("%Y-%m-%d") if "FECHA_SIDE" in merged else pd.to_datetime(merged["FECHA"], errors="coerce").dt.strftime("%Y-%m-%d")
    # Sidecar FECHA is renamed only when canonical history also has FECHA.
    date_match = bool(date_hist.notna().all() and date_side.notna().all() and (date_hist == date_side).all())
    checks.append(_check("date_matches_history", date_match, f"mismatches={int((date_hist != date_side).sum())}"))

    times_ok = bool(merged["SCHEDULED_TIME_LOCAL"].str.fullmatch(TIME_RE).all())
    checks.append(_check("scheduled_time_format", times_ok, "HH:MM local time"))
    urls = merged["SOURCE_URL"].str.strip()
    urls_ok = bool(urls.str.match(r"^https?://[^\s]+$", case=False).all())
    invalid_urls = int((~urls.str.match(r"^https?://[^\\s]+$", case=False)).sum())
    checks.append(_check("source_urls_present", urls_ok, f"invalid={invalid_urls}"))
    record_ok = bool(merged["SOURCE_RECORD_ID"].str.strip().ne("").all())
    checks.append(_check("source_record_ids_present", record_ok, f"empty={int(merged['SOURCE_RECORD_ID'].str.strip().eq('').sum())}"))
    verified = pd.to_datetime(merged["VERIFIED_AT_UTC"], utc=True, errors="coerce")
    verified_ok = bool(verified.notna().all())
    checks.append(_check("verification_timestamp_utc", verified_ok, f"invalid={int(verified.isna().sum())}"))
    hashes = merged["EVIDENCE_SHA256"].str.strip()
    hash_ok = bool(hashes.str.fullmatch(SHA256_RE).all())
    checks.append(_check("evidence_sha256", hash_ok, f"invalid={int((~hashes.str.fullmatch(SHA256_RE)).sum())}"))

    passed = all(c["status"] == "PASS" for c in checks)
    if not passed:
        return {"state": "BLOCKED", "checks": checks}, None

    classic = merged.loc[slot == "CLASSIC", history.columns.drop("_contest_key")].copy()
    # Restore the canonical history column order and values only.
    classic = classic[history.columns.drop("_contest_key")]
    report = {
        "state": "PASS_CLASSIC_VIEW_READY",
        "history_rows": int(len(history)),
        "sidecar_rows": int(len(sidecar)),
        "classic_rows": int(len(classic)),
        "de_las_tres_rows": int((slot == "DE_LAS_TRES").sum()),
        "history_sha256": hashlib.sha256(history_path.read_bytes()).hexdigest(),
        "sidecar_sha256": hashlib.sha256(sidecar_path.read_bytes()).hexdigest(),
        "checks": checks,
        "policy": "canonical history unchanged; derived Classic-only view; no inference for missing evidence",
    }
    return report, classic


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", type=Path, required=True)
    parser.add_argument("--sidecar", type=Path, required=True)
    parser.add_argument("--out-history", type=Path, required=True)
    parser.add_argument("--out-report", type=Path, required=True)
    args = parser.parse_args()
    report, classic = validate_modality_sidecar(args.history, args.sidecar)
    args.out_report.parent.mkdir(parents=True, exist_ok=True)
    args.out_report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if classic is None:
        # Remove stale derivatives so a failed rerun cannot leave an old view looking current.
        if args.out_history.exists():
            args.out_history.unlink()
        print("BLOCKED: modality sidecar failed closed; no derived history emitted")
        return 2
    args.out_history.parent.mkdir(parents=True, exist_ok=True)
    classic.to_csv(args.out_history, index=False)
    print(f"PASS: Classic-only rows={len(classic)}; canonical history unchanged")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
