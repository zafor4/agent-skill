---
name: sql-copilot
description: Explores a SQLite schema and runs read-only SELECT queries with explanations. Use when the user mentions SQL, database queries, SQLite, table schemas, or wants to query structured data without modifying the database.
---

# SQL Co-pilot

Work from this skill folder as the current working directory. Use only paths relative to here. Use `python` or `python3` for Python 3.10+.

## Rules

- **Read-only**: only `SELECT` (and `WITH ... SELECT`) statements. Never `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, or PRAGMA that changes state.
- Never modify or delete the database file except via the provided `init_sample_db.py` when the user explicitly asks to reset the demo database.
- Run queries only through `scripts/run_query.py`; do not connect with other tools that might write.
- Explain results in plain language; do not invent row counts or values not returned by the script.

## Workflow

1. If the database is missing or the user wants the demo data, create it:
   ```bash
   python scripts/init_sample_db.py
   ```
   Default database path: `samples/demo.db`
2. Show schema:
   ```bash
   python scripts/show_schema.py samples/demo.db
   ```
3. Draft a **read-only** SQL query that answers the user's question.
4. Execute:
   ```bash
   python scripts/run_query.py samples/demo.db "<SQL SELECT statement>"
   ```
   Use one line for simple queries or pass a file:
   ```bash
   python scripts/run_query.py samples/demo.db --file queries/my_query.sql
   ```
5. **Stop and report**: the query used, row count, result preview (from script output), and a short interpretation.

## Output format

Report with sections: **Schema notes**, **Query** (SQL in a fenced block), **Results** (row count + table from script), **Interpretation**.

See [examples.md](examples.md) for sample commands.