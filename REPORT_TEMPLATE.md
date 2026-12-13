# Agent Skills Assignment Report

**Student ID:** _______________  
**Group members:** _______________  
**Date:** _______________

---

## Skill 1: data-analyst

**What it does:** Profiles CSVs via `scripts/profile_csv.py`; optional histograms via `scripts/chart_column.py`. Never modifies the source file.

**Test prompt (do not name the skill):** “Profile `samples/sales_sample.csv`, list columns with missing data, and save a histogram of `units` under `outputs/`.”

**Harness & model:** _______________ (include **one run with LM Studio + local model**: model name _______________)

**Screenshot:** _attach — show agent running the profile/chart commands_

**Something that failed & fix:** _Example: agent wrote pandas inline instead of script → re-prompted “follow SKILL.md workflow step 3”; or pip missing → step 2 install._

**Expected highlights (verify against output):** 12 rows; `units` has 1 missing; chart at `outputs/units.png`.

---

## Skill 2: sql-copilot

**What it does:** `init_sample_db.py` builds synthetic DB; `show_schema.py` lists tables; `run_query.py` runs **SELECT only**.

**Test prompt:** “Create the demo database, show schema, then quantity sold per book title.”

**Harness & model:** _______________

**Screenshot:** _attach — schema + query result_

**Something that failed & fix:** _Example: multi-line SQL broke in shell → used `--file queries/total_qty_by_title.sql`._

**Expected:** `Gitanjali` total_qty 5; `Analytical Engine Notes` and `Devi` at 3.

---

## Skill 3: code-reviewer

**What it does:** Checklist-based Python review; instructions-only.

**Test prompt:** “Review `samples/example_weak.py` for security and quality issues.”

**Harness & model:** _______________

**Screenshot:** _attach — structured review with Critical section_

**Something that failed & fix:** _Example: vague feedback → re-ran asking for checklist table and line references._

**Expected critical issues:** `eval()` on file contents, bare `except`, hard-coded password, resource leak on `open()`.

---

_Keep this document to **2 pages** when exporting to PDF. Submit with `StudentID_skills.zip`._