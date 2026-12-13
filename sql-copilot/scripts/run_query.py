#!/usr/bin/env python3
"""Run a single read-only SQL statement against SQLite; print CSV to stdout."""
from __future__ import annotations

import csv
import re
import sqlite3
import sys
from io import StringIO
from pathlib import Path

FORBIDDEN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|REINDEX|VACUUM)\b",
    re.IGNORECASE,
)


def normalize_sql(sql: str) -> str:
    return " ".join(sql.strip().split())


def is_read_only(sql: str) -> bool:
    s = sql.strip().lstrip("(").upper()
    if FORBIDDEN.search(sql):
        return False
    return s.startswith("SELECT") or s.startswith("WITH")


def main() -> int:
    if len(sys.argv) < 3:
        print(
            "Usage: python scripts/run_query.py <path-to.db> \"<SQL>\"\n"
            "   or: python scripts/run_query.py <path-to.db> --file <path.sql>",
            file=sys.stderr,
        )
        return 1
    db_path = Path(sys.argv[1])
    if not db_path.is_file():
        print(f"Database not found: {db_path}", file=sys.stderr)
        return 1
    if sys.argv[2] == "--file":
        if len(sys.argv) != 4:
            print("Missing path after --file", file=sys.stderr)
            return 1
        sql = Path(sys.argv[3]).read_text(encoding="utf-8")
    else:
        sql = sys.argv[2]
    if not is_read_only(sql):
        print("Only read-only SELECT (or WITH ... SELECT) queries are allowed.", file=sys.stderr)
        return 1
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        headers = [d[0] for d in cur.description] if cur.description else []
    finally:
        conn.close()
    buf = StringIO()
    writer = csv.writer(buf)
    if headers:
        writer.writerow(headers)
    writer.writerows(rows)
    print(f"rows: {len(rows)}")
    print(buf.getvalue().rstrip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())