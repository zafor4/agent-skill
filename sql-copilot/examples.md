# Examples

```bash
python scripts/init_sample_db.py
python scripts/show_schema.py samples/demo.db
python scripts/run_query.py samples/demo.db --file queries/total_qty_by_title.sql
```

Read-only guard (must fail):

```bash
python scripts/run_query.py samples/demo.db "DELETE FROM books"
```