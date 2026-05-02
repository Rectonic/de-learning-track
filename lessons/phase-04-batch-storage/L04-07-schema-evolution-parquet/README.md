---
lesson_code: L04-07
phase: 4
order: 7
title: Schema drift recovery в Parquet
duration_hours: 2
prerequisites: [L02-09]
project: P6
artifacts: [schema-evolution-lab/]
tags: [schema-evolution, parquet, drift, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Vendor добавил поле → старые Parquet без него, новые — с ним. Reader спотыкается. Recovery: schema merging, defaulting, или explicit cast layer. Без понимания как Parquet handles missing/added cols — debugging часами.

## Outcomes
- Создаёшь partitions с разной schema, читаешь обе с merging.
- Знаешь что pyarrow/Spark делают по умолчанию (schema mismatch error).
- Применяешь schema unification: missing col → null, type widening (int32 → int64).

## Prerequisites
- [[L02-09-schema-drift-detection|L02-09]].

## Концепт

> [!abstract] Mental model
> Parquet файл self-describing — schema embedded. Если 10 файлов имеют чуть разный schema — reader должен решить как их объединить. По умолчанию — fail. С explicit `unify_schemas` или Spark `mergeSchema=true` — merge.

### Сценарии

1. **Added optional col.** Старые файлы без `coupon_code`, новые — с ним. Read merged → null для старых.
2. **Type widening.** Старые `int32`, новые `int64`. Reader cast int32 → int64 (lossless).
3. **Type breaking.** Старые `string`, новые `int`. Read fails — нужен explicit cast layer в bronze→silver.
4. **Renamed col.** Parquet видит как drop+add. Без alias map — данные потеряны.

### Pyarrow

```python
import pyarrow.dataset as ds
dataset = ds.dataset("bronze/orders", format="parquet", partitioning="hive")
print(dataset.schema)  # unified schema (если совместимо)
table = dataset.to_table()  # null для missing cols
```

### Spark

```python
df = spark.read.option("mergeSchema", "true").parquet("s3://bronze/orders")
```

### Recovery patterns

1. **Unification layer в bronze→silver.** Cast/default missing cols. Schema versions tracked.
2. **Iceberg/Delta.** Schema evolution first-class. `ALTER TABLE ADD COLUMN`.
3. **Quarantine.** Файлы с breaking type — в `quarantine/schema_violation/`, alert.

## Шаги
1. `make seed` — создаёт 3 partition с evolving schema.
2. `make read-naive` — pyarrow без unify → error на mismatched type.
3. `make read-merge` — `unify_schemas=True` → success с null padding.
4. Смоделируй breaking change → quarantine path.

> [!warning] Сценарий
> Vendor добавил `tax_amount`. Старые файлы без него. dbt staging падает.

> [!success]- Разбор
> Bronze: `unify_schemas=True` → null для старых. Staging: `coalesce(tax_amount, 0)` либо явный default. Document schema_version bump в manifest.

## Quiz
[[L04-07-schema-evolution-parquet/quiz|Quiz]]

## Anki
[[L04-07-schema-evolution-parquet/anki.csv|anki.csv]]

## External repos
[[L04-07-schema-evolution-parquet/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `bronze/schema-evolution-lab/` examples + `src/retail360/bronze/schema_unify.py`.

## Exit criteria
- [ ] Lab: 3 partitions с разной schema читаются merged.
- [ ] Test: breaking type вызывает quarantine.
- [ ] Документ: какие changes safe vs breaking в Parquet.

## Spaced repetition
- D7: что pyarrow делает по умолчанию при schema mismatch.
- D30: расскажи 3 типа safe schema changes.
