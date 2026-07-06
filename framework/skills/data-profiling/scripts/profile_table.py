#!/usr/bin/env python3
"""Profile the columns of a CSV file. Standard library only — no dependencies.

Usage:
    python profile_table.py <path-to-csv> [--delimiter ,] [--sample 5] [--max-rows N]

Outputs a per-column profile: type guess, non-null count, null %, distinct count,
cardinality ratio, min/max (numeric or lexicographic), and a few sample distinct values.
Intended for Stage 3 (data profiling) of the analytics agent fleet.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
from collections import Counter


def _guess_type(value: str) -> str:
    """Best-effort scalar type guess for a single cell value."""
    if value is None or value == "":
        return "empty"
    v = value.strip()
    try:
        int(v)
        return "integer"
    except ValueError:
        pass
    try:
        float(v)
        return "float"
    except ValueError:
        pass
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            dt.datetime.strptime(v, fmt)
            return "datetime"
        except ValueError:
            continue
    if v.lower() in ("true", "false", "yes", "no", "y", "n", "0", "1"):
        return "boolean?"
    return "string"


def _dominant_type(types: Counter) -> str:
    non_empty = {k: c for k, c in types.items() if k != "empty"}
    if not non_empty:
        return "empty"
    return max(non_empty, key=non_empty.get)


def profile_csv(path: str, delimiter: str = ",", sample: int = 5, max_rows: int | None = None) -> dict:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh, delimiter=delimiter)
        headers = reader.fieldnames or []
        non_null = {h: 0 for h in headers}
        distinct: dict[str, set] = {h: set() for h in headers}
        types: dict[str, Counter] = {h: Counter() for h in headers}
        numeric_min: dict[str, float] = {}
        numeric_max: dict[str, float] = {}
        total = 0
        for row in reader:
            if max_rows is not None and total >= max_rows:
                break
            total += 1
            for h in headers:
                val = (row.get(h) or "").strip()
                t = _guess_type(val)
                types[h][t] += 1
                if val != "":
                    non_null[h] += 1
                    if len(distinct[h]) < 10000:  # cap memory
                        distinct[h].add(val)
                    if t in ("integer", "float"):
                        f = float(val)
                        numeric_min[h] = f if h not in numeric_min else min(numeric_min[h], f)
                        numeric_max[h] = f if h not in numeric_max else max(numeric_max[h], f)

    columns = []
    for h in headers:
        d = len(distinct[h])
        nn = non_null[h]
        col = {
            "name": h,
            "type": _dominant_type(types[h]),
            "non_null": nn,
            "null_pct": round(100 * (total - nn) / total, 2) if total else 0.0,
            "distinct": d,
            "cardinality_ratio": round(d / nn, 4) if nn else 0.0,
            "is_candidate_key": bool(nn == total and d == total and total > 0),
            "sample_values": sorted(list(distinct[h]))[:sample],
        }
        if h in numeric_min:
            col["min"] = numeric_min[h]
            col["max"] = numeric_max[h]
        columns.append(col)

    return {"file": path, "row_count": total, "column_count": len(headers), "columns": columns}


def main() -> int:
    ap = argparse.ArgumentParser(description="Profile a CSV file's columns (stdlib only).")
    ap.add_argument("path", help="Path to the CSV file")
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--sample", type=int, default=5, help="Sample distinct values per column")
    ap.add_argument("--max-rows", type=int, default=None, help="Limit rows scanned")
    args = ap.parse_args()
    try:
        result = profile_csv(args.path, args.delimiter, args.sample, args.max_rows)
    except FileNotFoundError:
        print(f"ERROR: file not found: {args.path}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
