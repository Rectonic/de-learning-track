---
lesson_code: L04-06
phase: 4
order: 6
title: Backfill window и idempotent overwrite
duration_hours: 2
prerequisites: [L04-04, L02-02]
project: P6
artifacts: [runbooks/backfill-orders.md]
tags: [backfill, idempotency, overwrite, partitioning, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Bug в pipeline → 30 дней broken bronze. Re-run должен **переписать** именно эти 30 дней без побочных эффектов на соседние партиции. Idempotent overwrite by partition — основной mechanism backfill.

## Outcomes
- Пишешь backfill job: `--from 2026-04-01 --to 2026-04-30` переписывает только эти партиции.
- Используешь `existing_data_behavior="delete_matching"` (pyarrow) или `INSERT OVERWRITE` (Spark).
- Документируешь backfill runbook: triggers, validation, rollback.

## Prerequisites
- [[L04-04-partitioning-by-date|L04-04]].
- [[L02-02-idempotency-and-manifest|L02-02]].

## Концепт

> [!abstract] Mental model
> Idempotent overwrite by partition — single mechanism что делает backfill безопасным. Запускай N раз — результат идентичен. Partition-aware: трогаются только matching директории.

### Pyarrow

```python
pq.write_to_dataset(
    new_data,
    root_path="bronze/orders",
    partition_cols=["order_date"],
    existing_data_behavior="delete_matching",  # ключевой arg
)
```

`delete_matching` удаляет partitions из `new_data` перед записью. Соседние партиции не трогаются.

### Spark

```python
spark.conf.set("spark.sql.sources.partitionOverwriteMode", "dynamic")
df.write.mode("overwrite").partitionBy("order_date").parquet("s3://bronze/orders")
```

`dynamic` mode = только партиции, которые есть в `df`.

### Backfill runbook (template)

```markdown
# Backfill orders 2026-04-01..2026-04-30

## Trigger
- Bug XYZ-123: schema cast wrong для apr 1–30.

## Steps
1. Block downstream DAGs (pause Airflow).
2. Run: `retail360 ingest orders --since 2026-04-01 --until 2026-05-01 --out s3://bronze/`.
3. Manifest проверить: row_count матч expected.
4. Run dbt: `dbt run --select stg_orders+ --vars '{"backfill_start": "2026-04-01"}'`.
5. Validate: `SELECT count(*), sum(amount) FROM bronze.orders WHERE order_date BETWEEN '2026-04-01' AND '2026-04-30'`.
6. Resume DAGs.

## Rollback
- Backup partitions перед overwrite в `bronze_archive/run_id=<>/`.
- Если новые данные wrong: copy archive обратно.
```

## Шаги
1. `make seed` — 30 дней orders.
2. `make backfill --from 2026-04-10 --to 2026-04-15` — переписывает только эти 6 дней.
3. Проверь mtime соседних партиций — должны быть unchanged.

> [!warning] Сценарий
> `mode("overwrite")` без `partitionOverwriteMode=dynamic` запустили на S3 bronze с 5 годами данных.

> [!success]- Разбор
> Spark `static` overwrite по умолчанию УДАЛЯЕТ ВСЁ под path и пишет заново. 5 лет данных потеряны если не было versioning. Защита: всегда set `dynamic`, проверь backup, S3 versioning enabled.

## Quiz
[[L04-06-backfill-window-idempotent-overwrite/quiz|Quiz]]

## Anki
[[L04-06-backfill-window-idempotent-overwrite/anki.csv|anki.csv]]

## External repos
[[L04-06-backfill-window-idempotent-overwrite/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `runbooks/backfill-orders.md` + `src/retail360/backfill.py`.

## Exit criteria
- [ ] Backfill CLI принимает `--from --to`.
- [ ] `existing_data_behavior="delete_matching"` в pyarrow / `dynamic` в Spark.
- [ ] Runbook: trigger / steps / validation / rollback.
- [ ] Соседние партиции не trogаются (mtime проверен).

## Spaced repetition
- D7: что делает `delete_matching` в pyarrow.
- D30: Spark static vs dynamic overwrite.
