#!/usr/bin/env python3
"""Run quick smoke tests for all three skills. Execute from assignment root."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"


def python_for_data_analyst() -> str:
    try:
        import pandas  # noqa: F401
    except ImportError:
        if not VENV.is_dir():
            subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
        pip = VENV / ("Scripts/pip.exe" if sys.platform == "win32" else "bin/pip")
        py = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        subprocess.run(
            [str(pip), "install", "-r", str(ROOT / "data-analyst" / "requirements.txt")],
            check=True,
        )
        return str(py)
    return sys.executable


def run(cmd: list[str], cwd: Path) -> None:
    print(f"\n>> {' '.join(cmd)}  (cwd={cwd.name})")
    subprocess.run(cmd, cwd=cwd, check=True)


def main() -> int:
    py = python_for_data_analyst()
    da = ROOT / "data-analyst"
    sql = ROOT / "sql-copilot"

    run([py, "scripts/profile_csv.py", "samples/sales_sample.csv"], da)
    run(
        [py, "scripts/chart_column.py", "samples/sales_sample.csv", "units", "outputs/units.png"],
        da,
    )
    run([py, "scripts/init_sample_db.py"], sql)
    run([py, "scripts/show_schema.py", "samples/demo.db"], sql)
    run(
        [py, "scripts/run_query.py", "samples/demo.db", "SELECT COUNT(*) AS n FROM books"],
        sql,
    )
    bad = subprocess.run(
        [py, "scripts/run_query.py", "samples/demo.db", "DELETE FROM books"],
        cwd=sql,
        capture_output=True,
        text=True,
    )
    if bad.returncode == 0:
        print("FAIL: DELETE query should be rejected")
        return 1
    print("OK: read-only guard rejected DELETE")

    print("\nAll smoke tests passed. Code-reviewer is instructions-only (test in harness).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())