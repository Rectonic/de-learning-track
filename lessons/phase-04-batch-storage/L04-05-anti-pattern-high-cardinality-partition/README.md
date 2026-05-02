---
lesson_code: L04-05
phase: 4
order: 5
title: Anti-pattern — high-cardinality partition
duration_hours: 1.5
prerequisites: [L04-04]
project: P6
artifacts: [anti-pattern note]
tags: [partitioning, anti-pattern, small-files, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> «Partition by everything that's filtered» — самая частая ошибка juniors. Запартиционировал по customer_id и created event_id → 100k+ directories с 1KB файлами → query медленнее unpartitioned. Этот урок — практическая демонстрация почему.

## Outcomes
- Воспроизводишь small files problem на Retail 360.
- Объясняешь cost: filesystem metadata, S3 LIST cost, listing throughput.
- Знаешь альтернативы: bucketing, sort within partition, secondary index.

## Prerequisites
- [[L04-04-partitioning-by-date|L04-04]].

## Концепт

> [!abstract] Mental model
> Каждый partition = directory + минимум 1 file. 100k partitions × 1KB file ≪ 1 partition × 100MB file. Reading 100k tiny files в S3 — 100k API calls + ×100 latency.

### Симптомы

- Listings занимают минуты (S3 LIST throttling).
- DuckDB/Spark медленнее на partitioned vs single file.
- HDFS NameNode runs out of memory (каждый file = ~150 bytes RAM).

### Demo

```python
# 1M orders, partition by order_id (cardinality = 1M)
pq.write_to_dataset(table, root_path="bad/", partition_cols=["order_id"])
# → 1M directories, each ~1KB. Listing занимает 5+ min.

# vs partition by order_date (cardinality = 30)
pq.write_to_dataset(table, root_path="good/", partition_cols=["order_date"])
# → 30 directories, each ~30MB. Listing мгновенно.
```

### Альтернативы high-cardinality lookup

1. **Sort within partition.** `partition_cols=["order_date"]`, sort by `customer_id` внутри. Parquet row-group statistics закроют pruning.
2. **Bucketing (Iceberg/Spark).** `bucketing_column → bucket(N)`, fixed N=64/128. Hash distribution + filter pushdown.
3. **Secondary index** (только Iceberg/Delta). Min-max stats per file.

## Шаги
1. `make demo-bad` — partition by order_id, замерь file count + listing time.
2. `make demo-good` — partition by order_date, sort by customer_id внутри.
3. Сравни DuckDB query latency.

> [!warning] Сценарий
> 50TB Parquet partitioned by `(country, customer_id)` в S3. Listing занимает 20 min на каждый Spark job startup.

> [!success]- Разбор
> Re-write to partition by date only, sort by `(country, customer_id)` внутри. Iceberg compaction если уже на Iceberg. ADR с cost estimate.

## Quiz
[[L04-05-anti-pattern-high-cardinality-partition/quiz|Quiz]]

## Anki
[[L04-05-anti-pattern-high-cardinality-partition/anki.csv|anki.csv]]

## External repos
[[L04-05-anti-pattern-high-cardinality-partition/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `docs/storage/partitioning-anti-patterns.md`.

## Exit criteria
- [ ] Demo: partition by order_id показывает 1M+ files и slow listing.
- [ ] Документ с правилом cardinality budget (30–3650).
- [ ] Альтернативы описаны.

## Spaced repetition
- D7: cardinality bound для partition column.
- D30: что делать с уже партиционированной по customer_id таблицей.
