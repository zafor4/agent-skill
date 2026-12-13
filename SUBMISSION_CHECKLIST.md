# Full-marks checklist (CSE638)

## Artifact quality (you have this in repo)

- [x] Three folders, three **different** areas (data analysis, databases, code)
- [x] Folder names = YAML `name` (lowercase-hyphens)
- [x] Two skills with `scripts/` + `requirements.txt`; one instructions-only
- [x] Numbered workflow, exact commands, **stop and report** step
- [x] Rules section (no data mutation, read-only SQL, no invented stats)
- [x] Portable paths (relative; `python` / `python3`; no harness-specific tools)
- [x] Synthetic samples only
- [x] `python run_smoke_tests.py` passes

## What **you** must still do (rubric: test evidence)

- [ ] Test **data-analyst** in a harness without naming the skill (natural prompt)
- [ ] Test **sql-copilot** the same way
- [ ] Test **code-reviewer** on `code-reviewer/samples/example_weak.py`
- [ ] Repeat **at least one** skill in **LM Studio** (or similar) with a **local** model
- [ ] Screenshot each test (agent following workflow / running scripts)
- [ ] Write report (≤2 pages): per skill — purpose, test prompt, screenshot, harness+model, **one failure + fix**
- [ ] Zip **only** `data-analyst/`, `sql-copilot/`, `code-reviewer/` as `YourStudentID_skills.zip`
- [ ] Submit zip + report (group submission per assignment)

## Suggested natural test prompts (do not name the skill)

| Skill | Prompt |
|-------|--------|
| data-analyst | “I have a CSV at `samples/sales_sample.csv`. Profile it, tell me missing values, and save a histogram of `units`.” |
| sql-copilot | “Set up the demo SQLite DB, show the schema, then total quantity sold per book title.” |
| code-reviewer | “Review this Python file for security and quality: `samples/example_weak.py`” (run from code-reviewer folder) |

## Common grader deductions to avoid

- Zip includes extra top-level files instead of **three folders only**
- Skill never runs the provided script (agent improvises pandas/SQL instead)
- Report missing **local model** test or **failure + fix**
- Description too vague — agent does not auto-select skill