# Sandbox — L04-04 Partitioning by date

## Файлы
- `templates/partition_writer.py` — partitioned + single Parquet write.

## Run
```bash
python templates/partition_writer.py
```

DuckDB compare:
```sql
EXPLAIN ANALYZE SELECT COUNT(*) FROM read_parquet('bronze/orders/**/*.parquet', hive_partitioning=true)
WHERE order_date = DATE '2026-04-15';

EXPLAIN ANALYZE SELECT COUNT(*) FROM read_parquet('bronze_single/orders.parquet')
WHERE order_date = DATE '2026-04-15';
```
