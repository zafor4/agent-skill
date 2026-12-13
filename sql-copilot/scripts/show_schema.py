#!/usr/bin/env python3
"""Print tables and columns for a SQLite database."""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/show_schema.py <path-to.db>", file=sys.stderr)
        return 1
    db_path = Path(sys.argv[1])
    if not db_path.is_file():
        print(f"Database not found: {db_path}", file=sys.stderr)
        return 1
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    )
    tables = [r[0] for r in cur.fetchall()]
    for table in tables:
        print(f"TABLE {table}")
        cur.execute(f"PRAGMA table_info({table})")
        for cid, name, col_type, notnull, default, pk in cur.fetchall():
            nn = " NOT NULL" if notnull else ""
            print(f"  - {name} {col_type}{nn}")
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())