#!/usr/bin/env python3
"""Print a JSON profile of a CSV file (stdout)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd


def profile(path: Path) -> dict:
    df = pd.read_csv(path)
    missing = df.isna().sum().to_dict()
    dtypes = {c: str(t) for c, t in df.dtypes.items()}
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    describe = {}
    if numeric_cols:
        describe = df[numeric_cols].describe().to_dict()
    return {
        "file": str(path),
        "rows": int(len(df)),
        "columns": list(df.columns),
        "dtypes": dtypes,
        "missing_per_column": {k: int(v) for k, v in missing.items()},
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_summary": describe,
        "sample_rows": json.loads(df.head(5).to_json(orient="records")),
    }


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/profile_csv.py <path-to.csv>", file=sys.stderr)
        return 1
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        return 1
    print(json.dumps(profile(path), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
