# Sandbox — L02-07 Parquet с pyarrow

## Файлы
- `templates/schema.py` — pa.schema для orders/customers.
- `templates/parquet_writer.py` — atomic write_parquet, read_parquet, column pruning.
- `templates/test_parquet.py` — round-trip, schema equality, atomicity, nullable, pruning.

## Запуск
```bash
pip install pyarrow pytest
pytest templates/test_parquet.py -v
```
