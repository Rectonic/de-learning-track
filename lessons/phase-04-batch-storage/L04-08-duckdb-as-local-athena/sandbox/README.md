# Sandbox — L04-08 DuckDB as local Athena

## Файлы
- `templates/duckdb-on-minio.sql` — queries with httpfs/MinIO setup.
- `templates/seed_minio.py` — upload bronze/orders → MinIO bucket.

## Setup
1. Поднять MinIO compose (см. L03-02):
   ```bash
   docker compose -f ../../_shared/docker-compose-base.yml up -d minio
   ```
2. Sgenerate bronze/orders (см. L04-04 sandbox).
3. Upload в MinIO:
   ```bash
   python templates/seed_minio.py
   ```
4. Run query:
   ```bash
   duckdb -c ".read templates/duckdb-on-minio.sql"
   ```

## Athena equivalence
Скопируй те же queries (без `read_parquet(...)` обёртки) в Athena query editor — `bronze.orders` table читается аналогично.
