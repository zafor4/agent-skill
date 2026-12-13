---
name: data-analyst
description: Profiles CSV tabular data with pandas, answers column-level questions, and saves charts. Use when the user uploads or mentions a CSV, spreadsheet export, dataset profiling, EDA, or quick charts from a table file.
---

# Data Analyst

Work from this skill folder as the current working directory. Use only paths relative to here. On the host, use `python` or `python3`, whichever runs Python 3.10+.

## Rules

- Never modify, overwrite, or delete the user's original CSV.
- Write outputs only under `outputs/` (create it if missing).
- Use public or synthetic data only; do not request secrets or PII.
- If imports fail, create a venv in this folder and install once:
  ```bash
  python -m venv .venv
  # Windows: .venv\Scripts\activate
  # Linux/macOS: source .venv/bin/activate
  python -m pip install -r requirements.txt
  ```
- Report numbers only from script output; do not invent statistics.

## Workflow

1. Confirm the input CSV path (argument or `samples/sales_sample.csv` for a demo).
2. Install dependencies if needed:
   ```bash
   python -m pip install -r requirements.txt
   ```
3. Profile the file:
   ```bash
   python scripts/profile_csv.py "<path-to-csv>"
   ```
4. Read the printed JSON summary. Answer the user's questions using those facts.
5. If the user wants a chart for a numeric column, run:
   ```bash
   python scripts/chart_column.py "<path-to-csv>" "<column_name>" "outputs/chart_<column_name>.png"
   ```
6. **Stop and report**: paste the profile highlights, your interpretation, chart path (if any), and one limitation (e.g. missing values in a column).

## Output format

Use this structure in the final message:

```markdown
## Dataset profile
- Rows / columns: ...
- Missing values: ...
- Numeric summary: ...

## Answers
...

## Artifacts
- `outputs/...` (if created)

## Limitations
...
```

See [examples.md](examples.md) for expected demo output.