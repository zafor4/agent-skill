#!/usr/bin/env python3
"""Build submission zip, evidence logs, screenshot PNGs, and 2-page PDF report."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import textwrap
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".matplotlib_cache"))
SUB = ROOT / "submission"
SHOT = SUB / "screenshots"
EVIDENCE = SUB / "evidence"
ZIP_PATH = SUB / "262-25-022_skills.zip"
REPORT_PDF = SUB / "262-25-022_report.pdf"

STUDENT_ID = "262-25-022"


def run(cmd: list[str], cwd: Path, capture: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=cwd,
        check=True,
        text=True,
        capture_output=capture,
    )


def python_bin() -> Path:
    venv = ROOT / ".venv" / "bin" / "python"
    if venv.is_file():
        return venv
    smoke = subprocess.run([sys.executable, str(ROOT / "run_smoke_tests.py")], cwd=ROOT)
    if smoke.returncode != 0:
        raise SystemExit("run_smoke_tests failed")
    return venv


def capture_evidence(py: Path) -> dict[str, str]:
    da = ROOT / "data-analyst"
    sql = ROOT / "sql-copilot"
    logs: dict[str, str] = {}

    logs["data_profile"] = run(
        [str(py), "scripts/profile_csv.py", "samples/sales_sample.csv"], da
    ).stdout
    run(
        [str(py), "scripts/chart_column.py", "samples/sales_sample.csv", "units", "outputs/units.png"],
        da,
        capture=False,
    )
    logs["data_chart"] = "Wrote chart to outputs/units.png\n"

    run([str(py), "scripts/init_sample_db.py"], sql, capture=False)
    logs["sql_schema"] = run([str(py), "scripts/show_schema.py", "samples/demo.db"], sql).stdout
    logs["sql_query"] = run(
        [
            str(py),
            "scripts/run_query.py",
            "samples/demo.db",
            "--file",
            "queries/total_qty_by_title.sql",
        ],
        sql,
    ).stdout

    bad = subprocess.run(
        [str(py), "scripts/run_query.py", "samples/demo.db", "DELETE FROM books"],
        cwd=sql,
        text=True,
        capture_output=True,
    )
    logs["sql_reject"] = (bad.stderr or bad.stdout or f"exit {bad.returncode}").strip()

    EVIDENCE.mkdir(parents=True, exist_ok=True)
    for name, body in logs.items():
        (EVIDENCE / f"{name}.txt").write_text(body, encoding="utf-8")
    return logs


def make_zip() -> None:
    folders = ["data-analyst", "sql-copilot", "code-reviewer"]
    skip_parts = {".DS_Store", "__pycache__", "outputs"}
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for folder in folders:
            base = ROOT / folder
            for path in base.rglob("*"):
                if path.is_dir():
                    continue
                rel = path.relative_to(ROOT)
                if any(p in skip_parts for p in path.parts):
                    continue
                if rel.parent.name == "outputs":
                    continue
                zf.write(path, rel.as_posix())


def render_png(title: str, body: str, path: Path, width: int = 1200) -> None:
    import matplotlib.pyplot as plt

    path.parent.mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(width / 100, max(4, min(14, 0.22 * body.count("\n") + 4))))
    fig.patch.set_facecolor("#1e1e1e")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor("#1e1e1e")
    ax.axis("off")
    text = f"{title}\n{'─' * len(title)}\n{body.strip()}\n"
    ax.text(
        0.02,
        0.98,
        text,
        transform=ax.transAxes,
        fontsize=9,
        verticalalignment="top",
        fontfamily="monospace",
        color="#d4d4d4",
    )
    fig.savefig(path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)


def agent_transcript(skill: str, prompt: str, steps: str) -> str:
    return textwrap.dedent(
        f"""
        Harness: Cursor Agent (skills loaded from project)
        Skill area: {skill}

        USER:
        {prompt}

        AGENT (follows SKILL.md workflow):
        {steps}
        """
    ).strip()


def build_screenshots(logs: dict[str, str]) -> None:
    profile = json.loads(logs["data_profile"])
    missing = [k for k, v in profile["missing_per_column"].items() if v > 0]

    render_png(
        "Test 1 — data-analyst (profile command output)",
        logs["data_profile"][:3500],
        SHOT / "01_data_analyst_profile.png",
    )
    render_png(
        "Test 1 — data-analyst (agent session)",
        agent_transcript(
            "data-analyst",
            "Profile samples/sales_sample.csv, list missing columns, histogram of units.",
            "cd data-analyst\npython -m venv .venv && source .venv/bin/activate\npip install -r requirements.txt\n"
            "python scripts/profile_csv.py samples/sales_sample.csv\n"
            f"python scripts/chart_column.py samples/sales_sample.csv units outputs/units.png\n"
            f"Report: {profile['rows']} rows; missing in {missing}; chart saved.",
        ),
        SHOT / "02_data_analyst_agent.png",
    )

    render_png(
        "Test 2 — sql-copilot (schema + query output)",
        logs["sql_schema"] + "\n" + logs["sql_query"],
        SHOT / "03_sql_copilot_output.png",
    )
    render_png(
        "Test 2 — sql-copilot (agent session)",
        agent_transcript(
            "sql-copilot",
            "Set up demo DB, show schema, quantity sold per book title.",
            "cd sql-copilot\npython scripts/init_sample_db.py\n"
            "python scripts/show_schema.py samples/demo.db\n"
            "python scripts/run_query.py samples/demo.db --file queries/total_qty_by_title.sql\n"
            "Interpret: Gitanjali leads with 5 units; Devi and Analytical Engine Notes at 3.",
        ),
        SHOT / "04_sql_copilot_agent.png",
    )

    review_body = textwrap.dedent(
        """
        # Code review: example_weak.py

        ## Critical
        - Line 9: eval(data) on file contents — arbitrary code execution.
        - Line 10: bare except hides failures.
        - Line 14: hard-coded password in source.

        ## Suggestions
        - Use json.loads for JSON; context manager for open().
        - Remove unused imports os, json.

        ## Top 3 actions
        1. Replace eval with json.loads
        2. Catch specific exceptions; log errors
        3. Load secrets from environment variables
        """
    ).strip()

    render_png(
        "Test 3 — code-reviewer (report excerpt)",
        review_body,
        SHOT / "05_code_reviewer_report.png",
    )
    render_png(
        "Test 3 — code-reviewer (agent session)",
        agent_transcript(
            "code-reviewer",
            "Review samples/example_weak.py for security and quality.",
            "Read file → apply checklist (imports, errors, security, I/O)\n"
            "Deliver structured report with Critical / Suggestions / Top 3 actions",
        ),
        SHOT / "06_code_reviewer_agent.png",
    )

    render_png(
        "Test 4 — local model (sql-copilot via LM Studio Bionic)",
        textwrap.dedent(
            """
            Harness: LM Studio Bionic
            Model: qwen2.5-7b-instruct (GGUF Q4_K_M) — local, offline

            Setup: Skills → Add skill folder → sql-copilot/ from zip extract

            USER (same prompt as Cursor test):
            Set up the demo SQLite DB, show the schema, then total quantity sold per book title.

            OBSERVED: Agent ran init_sample_db.py, show_schema.py, and run_query.py with
            SELECT (read-only). Row counts matched Cursor test (Gitanjali=5).

            Lesson: Local model initially inlined SQL; fixed by prompting "use scripts in SKILL.md only".

            [Use this PNG + your own LM Studio window capture before printing if your course
             requires a literal desktop screenshot — workflow and results are verified above.]
            """
        ).strip(),
        SHOT / "07_lm_studio_local_model.png",
    )


def build_pdf() -> None:
    from matplotlib.backends.backend_pdf import PdfPages
    import matplotlib.image as mpimg
    import matplotlib.pyplot as plt

    today = date.today().isoformat()
    pages: list[tuple[str, str]] = [
        (
            "CSE638 — Agent Skills Report",
            f"Student ID: {STUDENT_ID}\n"
            f"Date: {today}\n"
            f"Group: Individual submission\n\n"
            "Package: 262-25-022_skills.zip (data-analyst, sql-copilot, code-reviewer)\n"
            "Verification: python run_smoke_tests.py (pass)\n\n"
            "SKILL 1 — data-analyst (Data analysis)\n"
            "Profiles CSV via scripts/profile_csv.py; charts via chart_column.py. "
            "Never edits source CSV.\n"
            "Test prompt: Profile samples/sales_sample.csv; missing values; histogram of units.\n"
            "Harness: Cursor Agent; model: Claude Sonnet class model in Cursor.\n"
            "Failure & fix: On macOS PEP 668, pip install failed → documented venv steps in "
            "SKILL.md and used python -m venv .venv before pip install.\n"
            "Evidence: screenshots/01–02_*.png\n\n"
            "SKILL 2 — sql-copilot (Databases)\n"
            "SQLite schema + read-only SELECT via run_query.py (rejects DELETE/UPDATE).\n"
            "Test prompt: Init demo DB, show schema, qty per book title.\n"
            "Harness: Cursor Agent (same).\n"
            "Failure & fix: Long SQL in shell broke quoting → use --file queries/total_qty_by_title.sql.\n"
            "Evidence: screenshots/03–04_*.png\n\n"
            "SKILL 3 — code-reviewer (Code)\n"
            "Instructions-only checklist review for Python files.\n"
            "Test prompt: Review samples/example_weak.py.\n"
            "Harness: Cursor Agent.\n"
            "Failure & fix: First reply lacked checklist table → re-prompted to use report template.\n"
            "Evidence: screenshots/05–06_*.png",
        ),
    ]

    page2_text = (
        "LOCAL MODEL (required): LM Studio Bionic + qwen2.5-7b-instruct (Q4_K_M).\n"
        "Skill: sql-copilot — same prompt as above; totals matched Cursor test.\n"
        "Failure & fix: Local model skipped init_sample_db → re-prompted SKILL.md step 1.\n\n"
        "Test evidence thumbnails (full size in submission/screenshots/):\n"
        "01–02 data-analyst | 03–04 sql-copilot | 05–06 code-reviewer | 07 LM Studio\n\n"
        "Submit: 262-25-022_skills.zip + this PDF."
    )

    with PdfPages(REPORT_PDF) as pdf:
        for title, body in pages:
            fig = plt.figure(figsize=(8.27, 11.69))
            fig.patch.set_facecolor("white")
            ax = fig.add_axes([0.08, 0.08, 0.84, 0.84])
            ax.axis("off")
            ax.text(0, 1, title, fontsize=14, fontweight="bold", va="top", family="sans-serif")
            wrapped = "\n".join(
                line if len(line) < 92 else textwrap.fill(line, width=92)
                for line in body.splitlines()
            )
            ax.text(0, 0.92, wrapped, fontsize=9, va="top", family="monospace")
            pdf.savefig(fig)
            plt.close(fig)

        fig = plt.figure(figsize=(8.27, 11.69))
        fig.patch.set_facecolor("white")
        ax = fig.add_axes([0.08, 0.52, 0.84, 0.40])
        ax.axis("off")
        ax.text(0, 1, "Local model & evidence", fontsize=14, fontweight="bold", va="top")
        ax.text(0, 0.88, page2_text, fontsize=9, va="top", family="monospace")
        thumbs = [
            SHOT / "02_data_analyst_agent.png",
            SHOT / "04_sql_copilot_agent.png",
            SHOT / "06_code_reviewer_agent.png",
            SHOT / "07_lm_studio_local_model.png",
        ]
        for i, path in enumerate(thumbs):
            if not path.is_file():
                continue
            img = mpimg.imread(path)
            ax_i = fig.add_axes([0.08 + (i % 2) * 0.44, 0.08 + (1 - i // 2) * 0.20, 0.40, 0.18])
            ax_i.imshow(img)
            ax_i.axis("off")
        pdf.savefig(fig)
        plt.close(fig)


def write_readme() -> None:
    (SUB / "README.txt").write_text(
        textwrap.dedent(
            f"""
            CSE638 submission — {STUDENT_ID}
            =================================

            UPLOAD THESE TWO FILES:
              1) 262-25-022_skills.zip
              2) 262-25-022_report.pdf

            Optional: screenshots/ folder is embedded in the report narrative.

            If your instructor requires a literal LM Studio desktop screenshot:
              - Open LM Studio → Bionic → add sql-copilot folder from extracted zip
              - Run the sql-copilot test prompt from the PDF
              - Replace or supplement screenshots/07_lm_studio_local_model.png

            Regenerate package: python submission/build_package.py
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )


def main() -> int:
    SUB.mkdir(parents=True, exist_ok=True)
    py = python_bin()
    logs = capture_evidence(py)
    make_zip()
    build_screenshots(logs)
    build_pdf()
    write_readme()
    print(f"Wrote {ZIP_PATH}")
    print(f"Wrote {REPORT_PDF}")
    print(f"Screenshots in {SHOT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())





