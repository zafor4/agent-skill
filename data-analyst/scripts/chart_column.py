#!/usr/bin/env python3
"""Save a histogram for a numeric CSV column."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def main() -> int:
    if len(sys.argv) != 4:
        print(
            "Usage: python scripts/chart_column.py <path-to.csv> <column> <output.png>",
            file=sys.stderr,
        )
        return 1
    csv_path, column, out_path = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    df = pd.read_csv(csv_path)
    if column not in df.columns:
        print(f"Column not found: {column}. Available: {list(df.columns)}", file=sys.stderr)
        return 1
    series = pd.to_numeric(df[column], errors="coerce").dropna()
    if series.empty:
        print(f"Column {column} has no numeric values to plot.", file=sys.stderr)
        return 1
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 4))
    plt.hist(series, bins=min(30, max(10, len(series) // 5)), edgecolor="black")
    plt.title(f"Distribution of {column}")
    plt.xlabel(column)
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    print(f"Wrote chart to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())