---
lesson_code: L04-04
phase: 4
order: 4
title: Partitioning by date (Hive-style)
duration_hours: 2
prerequisites: [L04-02]
project: P6
artifacts: [bronze/orders/order_date=]
tags: [partitioning, hive, parquet, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Partitioning by date = filter pushdown без чтения файлов. Query `WHERE order_date = '2026-04-28'` читает 1 партицию вместо всех 365. Для bronze/silver layers это самый высокоимпактный perf change.

## Outcomes
- Записываешь bronze partition by `order_date=YYYY-MM-DD` (Hive-style).
- Видишь как DuckDB/Spark делают partition pruning при `WHERE` clauses.
- Понимаешь cardinality pitfalls (готовится в L04-05).

## Prerequisites
- [[L04-02-csv-parquet-orc-benchmark|L04-02]].

## Концепт

> [!abstract] Mental model
> Partition = directory. `order_date=2026-04-28/` — это physical partition. Engine видит filter, лезет только в matching directories. ×100–1000 IO reduction на large datasets.

### Layout

```
bronze/orders/
  order_date=2026-04-26/
    part-000.parquet
  order_date=2026-04-27/
    part-000.parquet
  order_date=2026-04-28/
    part-000.parquet
```

### Запись с pyarrow

```python
import pyarrow.parquet as pq
pq.write_to_dataset(
    table,
    root_path="bronze/orders",
    partition_cols=["order_date"],
    existing_data_behavior="delete_matching",
)
```

### Чтение с partition pruning

```sql
-- DuckDB
SELECT * FROM read_parquet('bronze/orders/**/*.parquet', hive_partitioning=true)
WHERE order_date = '2026-04-28';
-- Читает только order_date=2026-04-28/
```

### Best practices

1. **Partition column = filter column.** Если query всегда по date — partition by date. Если по customer — НЕТ (см. L04-05).
2. **Cardinality 30–3650.** Date в днях для 1–10 лет — sweet spot.
3. **Partition value в имени файла нет.** Только в directory.
4. **Не over-partition.** `order_date=2026-04-28/hour=14/` редко полезно для batch.

## Шаги
1. `make seed` создаст 30 дней orders.
2. `make write` — partition by `order_date`.
3. DuckDB `EXPLAIN` query с filter — увидишь fewer files scanned.
4. Сравни с unpartitioned single-file version.

> [!warning] Сценарий
> Query `WHERE customer_id = 'C001234'` медленный. Junior предлагает partition by customer_id.

> [!success]- Разбор
> Customer cardinality — 100k+, partition по customer = 100k+ directories, каждая small. См. L04-05. Решение: partition by date + sort within file by customer_id (Parquet row-group statistics закроют pruning).

## Quiz
[[L04-04-partitioning-by-date/quiz|Quiz]]

## Anki
[[L04-04-partitioning-by-date/anki.csv|anki.csv]]

## External repos
[[L04-04-partitioning-by-date/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `bronze/orders/order_date=` структура.

## Exit criteria
- [ ] Bronze partitioned by date.
- [ ] DuckDB query с filter показывает меньше files в EXPLAIN.
- [ ] Документ: query latency before/after partitioning.

## Spaced repetition
- D7: что такое Hive-style partitioning.
- D30: cardinality bounds для good partition column.
