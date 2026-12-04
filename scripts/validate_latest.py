#!/usr/bin/env python3
"""
Validate data/latest.json schema and optionally sync/prune the Rolling 7-Day Watchlist
from a downloaded Google Drive `7-Day Watchlist Ledger.json` file.

Usage:
  python3 scripts/validate_latest.py data/latest.json
  python3 scripts/validate_latest.py data/latest.json --watchlist /tmp/watchlist.json --run-date 2026-12-05
"""
import argparse
import json
import sys
from pathlib import Path


def sync_watchlist(latest: dict, ledger_path: Path, run_date: str) -> None:
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    raw_items = ledger.get("items", [])
    active_items = [item for item in raw_items if item.get("event_date", "") >= run_date]
    active_items.sort(key=lambda x: x.get("event_date", ""))
    latest.setdefault("watchlist", {})
    latest["watchlist"]["last_updated"] = ledger.get("last_updated", run_date)
    latest["watchlist"]["policy"] = ledger.get(
        "policy",
        latest["watchlist"].get("policy", "Rolling 7-day cumulative watchlist; remove only when event_date < run_date.")
    )
    latest["watchlist"]["items"] = active_items
    print(f"[sync_watchlist] Loaded {len(raw_items)} ledger items -> kept {len(active_items)} active (event_date >= {run_date}).")


def validate(data: dict) -> list[str]:
    errors = []
    required_top = ["schema_version", "date", "updated_at_hkt", "tape", "step1", "step2", "step3", "watchlist", "neon_research", "cot", "matrix"]
    for key in required_top:
        if key not in data:
            errors.append(f"Missing top-level key: {key}")

    for step_key in ("step1", "step2"):
        step = data.get(step_key, {})
        for lang in ("zh", "en"):
            if lang not in step:
                errors.append(f"{step_key} missing language block: {lang}")
            else:
                if not isinstance(step[lang].get("list"), list) or not step[lang]["list"]:
                    errors.append(f"{step_key}.{lang}.list must be a non-empty list")

    if not isinstance(data.get("step3", {}).get("stories"), list) or not data["step3"]["stories"]:
        errors.append("step3.stories must be a non-empty list")

    wl_items = data.get("watchlist", {}).get("items", [])
    if not isinstance(wl_items, list):
        errors.append("watchlist.items must be a list")
    else:
        for i, item in enumerate(wl_items):
            for f in ("id", "event_date", "window_label", "fire_hint_hkt", "title", "confirmation_invalidation", "tickers"):
                if f not in item:
                    errors.append(f"watchlist.items[{i}] missing field: {f}")

    cot_items = data.get("cot", {}).get("items", [])
    if not isinstance(cot_items, list) or not cot_items:
        errors.append("cot.items must be a non-empty list")

    matrix_rows = data.get("matrix", [])
    if not isinstance(matrix_rows, list) or not matrix_rows:
        errors.append("matrix must be a non-empty list")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and optionally sync watchlist for data/latest.json")
    parser.add_argument("latest_json", type=Path, help="Path to data/latest.json")
    parser.add_argument("--watchlist", type=Path, help="Optional path to downloaded 7-Day Watchlist Ledger.json")
    parser.add_argument("--run-date", type=str, help="YYYY-MM-DD run date for expiry pruning (defaults to data.date)")
    args = parser.parse_args()

    data = json.loads(args.latest_json.read_text(encoding="utf-8"))
    run_date = args.run_date or data.get("date", "")

    if args.watchlist:
        sync_watchlist(data, args.watchlist, run_date)
        args.latest_json.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Enforce expiry pruning even without --watchlist
    if run_date and isinstance(data.get("watchlist", {}).get("items"), list):
        before = len(data["watchlist"]["items"])
        data["watchlist"]["items"] = [
            it for it in data["watchlist"]["items"] if it.get("event_date", "") >= run_date
        ]
        if len(data["watchlist"]["items"]) != before:
            args.latest_json.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"[prune] Removed {before - len(data['watchlist']['items'])} expired watchlist items (< {run_date}).")

    errors = validate(data)
    if errors:
        print("Validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    s1_n = len(data["step1"]["zh"]["list"])
    s2_n = len(data["step2"]["zh"]["list"])
    s3_n = len(data["step3"]["stories"])
    wl_n = len(data["watchlist"]["items"])
    mx_n = len(data["matrix"])
    print(f"Validation OK ({data['date']}): Step1={s1_n}, Step2={s2_n}, Step3={s3_n}, Watchlist={wl_n}, Matrix={mx_n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
