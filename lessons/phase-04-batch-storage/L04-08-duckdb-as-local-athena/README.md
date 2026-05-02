---
lesson_code: L04-08
phase: 4
order: 8
title: DuckDB как local Athena
duration_hours: 1.5
prerequisites: [L04-04]
project: P6
artifacts: [duckdb-on-minio.sql]
tags: [duckdb, athena, s3, minio, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> DuckDB читает Parquet с S3/MinIO напрямую, поддерживает hive partitioning, predicate pushdown и filter optimizations — практически clone Athena, но локально и бесплатно. Идеальный dev/test environment.

## Outcomes
- Запрашиваешь Parquet из MinIO bucket в DuckDB как Athena.
- Используешь `httpfs` extension для S3-compatible access.
- Запускаешь те же queries в Athena без change.

## Prerequisites
- [[L04-04-partitioning-by-date|L04-04]].
- [[L03-02-docker-compose-app-postgres-minio|L03-02]] — MinIO setup.

## Концепт

> [!abstract] Mental model
> DuckDB = embedded analytical SQL engine. С extension `httpfs` читает Parquet/CSV из S3. Hive partitioning, filter pushdown, parallel scans. Тот же SQL → Athena в production без переписывания.

### Setup

```sql
INSTALL httpfs;
LOAD httpfs;

SET s3_endpoint = 'localhost:9000';     -- MinIO local
SET s3_access_key_id = 'minioadmin';
SET s3_secret_access_key = 'minioadmin';
SET s3_use_ssl = false;
SET s3_url_style = 'path';
```

### Query

```sql
SELECT order_date, COUNT(*), SUM(amount_cents)/100.0 AS revenue
FROM read_parquet('s3://bronze/orders/**/*.parquet', hive_partitioning=true)
WHERE order_date BETWEEN DATE '2026-04-01' AND DATE '2026-04-30'
GROUP BY order_date
ORDER BY order_date;
```

### vs Athena

```sql
-- Athena syntax — почти идентичный
SELECT order_date, COUNT(*), SUM(amount_cents)/100.0 AS revenue
FROM bronze.orders
WHERE order_date BETWEEN DATE '2026-04-01' AND DATE '2026-04-30'
GROUP BY order_date
ORDER BY order_date;
```

Difference: Athena использует Glue catalog для table mapping, DuckDB — explicit path.

### Use cases

1. **Local dev** для Athena queries: одни и те же SELECT.
2. **dbt** с adapter `dbt-duckdb` локально, Athena в prod.
3. **Cost reduction:** ad-hoc analysis локально вместо Athena $5/TB scan.
4. **Cl**.

## Шаги
1. `make up` поднимает MinIO + DuckDB CLI.
2. `make seed` — bronze/orders/order_date= partitions.
3. `make query` — runs sample query.
4. Compare `EXPLAIN` с unpartitioned baseline.

> [!warning] Сценарий
> Athena query сканирует 1TB и стоит $5. Можно ли быстро prototype локально?

> [!success]- Разбор
> Скопируй representative partition (1 day, ~3GB) в local MinIO. DuckDB query тот же. Iterate query без cost. Когда финальный — run в Athena.

## Quiz
[[L04-08-duckdb-as-local-athena/quiz|Quiz]]

## Anki
[[L04-08-duckdb-as-local-athena/anki.csv|anki.csv]]

## External repos
[[L04-08-duckdb-as-local-athena/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `sql/local/duckdb-on-minio.sql` — set of queries.

## Exit criteria
- [ ] DuckDB читает MinIO с hive_partitioning.
- [ ] Query план показывает partition pruning.
- [ ] Query сравним с Athena syntax.

## Spaced repetition
- D7: что такое httpfs extension в DuckDB.
- D30: dbt-duckdb для local dev workflow.
