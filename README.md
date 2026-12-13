# CSE638 — Three Agent Skills

| Folder | Area | Scripts |
|--------|------|---------|
| `data-analyst/` | Data analysis | Yes |
| `sql-copilot/` | Databases | Yes |
| `code-reviewer/` | Code | Instructions only |

## Verify everything

From assignment root:

```bash
python3 run_smoke_tests.py
```

Creates `.venv` if needed and runs script tests for data-analyst and sql-copilot.

## Quick test (from each skill folder)

```bash
cd data-analyst && python -m pip install -r requirements.txt
python scripts/profile_csv.py samples/sales_sample.csv
python scripts/chart_column.py samples/sales_sample.csv units outputs/units.png

cd ../sql-copilot
python scripts/init_sample_db.py
python scripts/show_schema.py samples/demo.db
python scripts/run_query.py samples/demo.db "SELECT b.title, SUM(o.qty) AS total_qty FROM orders o JOIN books b ON b.id = o.book_id GROUP BY b.title"

cd ../code-reviewer
# Open SKILL.md in your harness and point the agent at samples/example_weak.py
```

## Submission

Zip the three folders as `StudentID_skills.zip`. Fill in `REPORT_TEMPLATE.md` (max 2 pages) with screenshots and export to PDF if required.
