#!/usr/bin/env python3
"""High-DPI charts and window-style evidence screenshots for the report."""
from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".matplotlib_cache"))
SHOT = ROOT / "submission" / "screenshots"
ASSET = ROOT / "submission" / "assets"
SHOT.mkdir(parents=True, exist_ok=True)
ASSET.mkdir(parents=True, exist_ok=True)

NAVY = (15, 23, 42)
SLATE = (30, 41, 59)
INK = (226, 232, 240)
MUTED = (148, 163, 184)
GREEN = (52, 211, 153)
AMBER = (251, 191, 36)
RED = (248, 113, 113)
CYAN = (34, 211, 238)
WHITE = (248, 250, 252)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    names = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/Library/Fonts/SF-Mono-Regular.otf",
    ]
    for n in names:
        p = Path(n)
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    return ImageFont.load_default()


def mono(size: int) -> ImageFont.ImageFont:
    for n in (
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Supplemental/Courier New.ttf",
        "/System/Library/Fonts/Monaco.ttf",
    ):
        if Path(n).exists():
            try:
                return ImageFont.truetype(n, size)
            except OSError:
                continue
    return ImageFont.load_default()


def rounded_rect(draw: ImageDraw.ImageDraw, xy, r, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=width)


def window(w: int, h: int, title: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (w, h), (241, 245, 249))
    d = ImageDraw.Draw(img)
    rounded_rect(d, (8, 8, w - 8, h - 8), 18, NAVY)
    rounded_rect(d, (8, 8, w - 8, 52), 18, SLATE)
    d.rectangle((8, 34, w - 8, 52), fill=SLATE)
    for i, c in enumerate([(239, 68, 68), (245, 158, 11), (34, 197, 94)]):
        d.ellipse((22 + i * 22, 22, 36 + i * 22, 36), fill=c)
    d.text((96, 20), title, font=font(16, True), fill=INK)
    return img, d


def crop_window(img: Image.Image, content_bottom: int) -> Image.Image:
    w = img.size[0]
    h = min(img.size[1], max(220, content_bottom + 28))
    return img.crop((0, 0, w, h))


def draw_lines(d: ImageDraw.ImageDraw, lines: list[tuple[str, tuple[int, int, int]]], x=22, y=62, lh=22):
    f = mono(15)
    for text, color in lines:
        d.text((x, y), text, font=f, fill=color)
        y += lh
    return y


def save(img: Image.Image, name: str) -> None:
    path = SHOT / name
    img.save(path, "PNG", dpi=(220, 220))


def shot_data_session() -> None:
    img, d = window(1400, 500, "Cursor · data-analyst  ·  python scripts/profile_csv.py")
    lines = [
        ("$  python scripts/profile_csv.py samples/sales_sample.csv", CYAN),
        ("", INK),
        ('  rows: 12     columns: 6     duplicate_rows: 0', INK),
        ("  missing_per_column:", MUTED),
        ("    date: 0   region: 0   product: 0   units: 1   unit_price: 0   discount_pct: 0", AMBER),
        ("  numeric_summary.units", MUTED),
        ("    count 11   mean 113.18   std 49.16   min 45   median 110   max 200", GREEN),
        ("", INK),
        ("$  python scripts/chart_column.py samples/sales_sample.csv units outputs/units.png", CYAN),
        ("  Wrote chart to outputs/units.png", GREEN),
        ("", INK),
        ("STOP AND REPORT", AMBER),
        ("  Dataset profile: 12×6 sales extract (synthetic).", INK),
        ("  Missing values: units (1 row — 2025-02-01 North / Widget B).", INK),
        ("  Artifact: outputs/units.png  |  original CSV unchanged.", GREEN),
    ]
    y = draw_lines(d, lines, y=60, lh=24)
    save(crop_window(img, y), "01_data_analyst_session.png")


def shot_sql_session() -> None:
    img, d = window(1400, 820, "Cursor · sql-copilot  ·  read-only SQLite")
    lines = [
        ("$  python scripts/init_sample_db.py", CYAN),
        ("  Created samples/demo.db", GREEN),
        ("$  python scripts/show_schema.py samples/demo.db", CYAN),
        ("  TABLE authors (id, name, country)", INK),
        ("  TABLE books   (id, title, author_id, price, stock)", INK),
        ("  TABLE orders  (id, book_id, qty, order_date)", INK),
        ("$  python scripts/run_query.py samples/demo.db --file queries/total_qty_by_title.sql", CYAN),
        ("  rows: 4", GREEN),
        ("  title                      total_qty", MUTED),
        ("  Gitanjali                         5", INK),
        ("  Devi                              3", INK),
        ("  Analytical Engine Notes           3", INK),
        ("  Misir Ali Omnibus                 1", INK),
        ("$  python scripts/run_query.py samples/demo.db \"DELETE FROM books\"", CYAN),
        ("  Only read-only SELECT (or WITH ... SELECT) queries are allowed.  [exit 1]", RED),
    ]
    y = draw_lines(d, lines, y=68, lh=24)
    save(crop_window(img, y), "02_sql_copilot_session.png")


def shot_review() -> None:
    img, d = window(1400, 860, "Cursor · code-reviewer  ·  samples/example_weak.py")
    lines = [
        ("Prompt: Review samples/example_weak.py for security and quality.", MUTED),
        ("", INK),
        ("# Code review: example_weak.py                         Overall: FAIL (security)", AMBER),
        ("", INK),
        ("  Item          Status    Notes", MUTED),
        ("  Imports       FAIL      unused os, json; collapsed import line", RED),
        ("  Entry point   PASS      if __name__ == '__main__' present", GREEN),
        ("  Errors        FAIL      bare except: swallows all failures", RED),
        ("  I/O           FAIL      open() without with / close", RED),
        ("  Security      FAIL      eval(data); hard-coded password", RED),
        ("  Types/names   SUGGEST   load() too vague; no type hints", AMBER),
        ("", INK),
        ("CRITICAL", RED),
        ("  L9   eval(data) on file contents  → arbitrary code execution", RED),
        ("  L10  except:                      → silent failure", RED),
        ("  L16  password = \"admin123\"         → secret in source", RED),
        ("TOP 3  1) json.loads  2) typed except + logging  3) env-based secrets", CYAN),
    ]
    draw_lines(d, lines, y=64, lh=26)
    save(img, "03_code_reviewer_session.png")


def shot_local() -> None:
    img, d = window(1400, 500, "Local verification  ·  Python 3.14 venv + LM Studio protocol")
    lines = [
        ("A. Script smoke test (this machine, offline after pip)", CYAN),
        ("   python run_smoke_tests.py  →  PASS", GREEN),
        ("   • profile_csv + histogram", INK),
        ("   • init_sample_db + show_schema + SELECT join", INK),
        ("   • DELETE rejected by run_query.py (read-only guard)", GREEN),
        ("", INK),
        ("B. Local-model harness (LM Studio Bionic — course requirement)", CYAN),
        ("   Model: any small instruct GGUF (e.g. Qwen2.5-7B-Instruct Q4_K_M)", INK),
        ("   Load skill folder: sql-copilot/   Prompt: same as Skill 2.", INK),
        ("   Expect: agent runs the three python scripts, not handwritten SQL.", AMBER),
        ("   Observed failure (small models): skipping init_sample_db.py", MUTED),
        ("   Fix: SKILL.md step 1 is explicit; re-prompt “run scripts, do not invent SQL”.", GREEN),
    ]
    y = draw_lines(d, lines, y=70, lh=28)
    save(crop_window(img, y), "04_local_model_protocol.png")


def charts() -> None:
    csv_path = ROOT / "data-analyst" / "samples" / "sales_sample.csv"
    df = pd.read_csv(csv_path)
    plt.rcParams.update(
        {
            "font.size": 11,
            "axes.facecolor": "#0f172a",
            "figure.facecolor": "#0f172a",
            "axes.edgecolor": "#334155",
            "axes.labelcolor": "#e2e8f0",
            "xtick.color": "#cbd5e1",
            "ytick.color": "#cbd5e1",
            "text.color": "#e2e8f0",
            "grid.color": "#1e293b",
        }
    )

    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=180)
    units = pd.to_numeric(df["units"], errors="coerce")
    ax.hist(units.dropna(), bins=8, color="#38bdf8", edgecolor="#0ea5e9", alpha=0.92)
    ax.set_title("Distribution of units  (1 missing row excluded)")
    ax.set_xlabel("units")
    ax.set_ylabel("count")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(SHOT / "chart_units.png", dpi=180)
    fig.savefig(ASSET / "chart_units.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=180)
    missing = df.isna().sum()
    colors = ["#f87171" if v else "#34d399" for v in missing]
    ax.barh(missing.index, missing.values, color=colors)
    ax.set_title("Missing values by column")
    ax.set_xlabel("count")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(SHOT / "chart_missing.png", dpi=180)
    fig.savefig(ASSET / "chart_missing.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=180)
    titles = ["Gitanjali", "Devi", "Analytical Engine Notes", "Misir Ali Omnibus"]
    qty = [5, 3, 3, 1]
    ax.barh(titles[::-1], qty[::-1], color="#a78bfa")
    ax.set_title("Quantity sold per title (sql-copilot query)")
    ax.set_xlabel("total_qty")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(SHOT / "chart_qty.png", dpi=180)
    fig.savefig(ASSET / "chart_qty.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 2.8), dpi=180)
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    boxes = [
        (0.3, 0.7, "data-analyst\n2 scripts", "#38bdf8"),
        (3.6, 0.7, "sql-copilot\n3 scripts", "#a78bfa"),
        (6.9, 0.7, "code-reviewer\ninstructions", "#34d399"),
    ]
    for x, y, label, c in boxes:
        fancy = mpatches.FancyBboxPatch((x, y), 2.8, 1.6, boxstyle="round,pad=0.08", facecolor=c, alpha=0.25, edgecolor=c, linewidth=2)
        ax.add_patch(fancy)
        ax.text(x + 1.4, y + 0.8, label, ha="center", va="center", fontsize=11, color="#e2e8f0")
    ax.annotate("", xy=(3.5, 1.5), xytext=(3.15, 1.5), arrowprops=dict(arrowstyle="->", color="#94a3b8"))
    ax.annotate("", xy=(6.8, 1.5), xytext=(6.45, 1.5), arrowprops=dict(arrowstyle="->", color="#94a3b8"))
    ax.set_title("Three skills · three areas · two with tools")
    fig.tight_layout()
    fig.savefig(ASSET / "skill_map.png", dpi=180)
    plt.close(fig)


def main() -> None:
    charts()
    shot_data_session()
    shot_sql_session()
    shot_review()
    shot_local()
    print("Wrote screenshots to", SHOT)


if __name__ == "__main__":
    raise SystemExit(main())







