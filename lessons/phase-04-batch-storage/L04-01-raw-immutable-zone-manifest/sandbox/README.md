# Sandbox — L04-01 Raw zone & manifest

## Файлы
- `templates/raw_writer.py` — atomic write + manifest.

## Quickstart
```python
from pathlib import Path
import pyarrow as pa
from raw_writer import write_raw_run

table = pa.table({"order_id": ["A", "B"], "amount_cents": [1000, 2500]})
manifest = write_raw_run(
    root=Path("./raw"),
    source="stripe",
    dataset="charges",
    table=table,
    logical_window={"from": "2026-04-27T00:00:00Z", "to": "2026-04-28T00:00:00Z"},
)
print(manifest.run_id, manifest.row_count)
```

## Read with DuckDB
```sql
SELECT * FROM read_parquet('raw/source=stripe/dataset=charges/**/*.parquet', hive_partitioning=true);
```
