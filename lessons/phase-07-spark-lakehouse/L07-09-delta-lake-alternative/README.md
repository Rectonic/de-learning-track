---
lesson_code: L07-09
phase: 7
order: 9
title: Delta Lake — альтернатива Iceberg
duration_hours: 2
prerequisites: [L07-08]
project: P6
artifacts: [delta-tables/, adr-iceberg-vs-delta.md]
tags: [spark, delta, lakehouse, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Delta Lake — другое крупное table format рядом с Iceberg. У них одинаковая концепция (ACID на Parquet), но разный execution: Delta = transaction log + Parquet, Iceberg = three-level metadata. Различия становятся важны, когда выбираешь под конкретный workload и stack. Без знания обоих — выбор по моде, а не по делу.

## Outcomes

После урока ты можешь:
1. Поднять Delta Lake локально и сделать MERGE / OPTIMIZE / VACUUM.
2. Объяснить структуру `_delta_log/` (JSON commits + checkpoints).
3. Сравнить Iceberg vs Delta по 5 критериям (catalog, multi-engine, optimize, change feed, ecosystem).
4. Принять обоснованное решение для Retail 360 (см. ADR).

## Prerequisites

- [[L07-08-iceberg-on-minio|L07-08]] — Iceberg как baseline для сравнения.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 7.
- `02_PROJECT_CATALOG.md` → P6 Lakehouse.

## Концепт

> [!abstract] Mental model
> Delta = `_delta_log/000000.json`, `000001.json`, ... + Parquet data files. Каждый JSON commit описывает diff (added files / removed files / metadata changes). Раз в 10 commits → checkpoint в Parquet (snapshot всех актуальных файлов). Reader: пройти от последнего checkpoint вперёд по JSON → знает текущее состояние таблицы.

### Setup

```python
spark = (SparkSession.builder
    .config("spark.jars.packages", "io.delta:delta-spark_2.12:3.1.0")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog",
        "org.apache.spark.sql.delta.catalog.DeltaCatalog")
    .getOrCreate())
```

### CREATE / MERGE / OPTIMIZE

```sql
CREATE TABLE retail.orders (
    order_id STRING, user_id STRING, amount DOUBLE,
    order_ts TIMESTAMP, country STRING
) USING DELTA
PARTITIONED BY (country)
LOCATION 's3a://retail360/delta/orders';

MERGE INTO retail.orders AS t
USING updates AS s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

OPTIMIZE retail.orders WHERE country = 'US';
OPTIMIZE retail.orders ZORDER BY (user_id);  -- multi-column locality

VACUUM retail.orders RETAIN 168 HOURS;       -- удалить файлы старше 7 дней
```

### Time travel

```sql
SELECT * FROM retail.orders VERSION AS OF 5;
SELECT * FROM retail.orders TIMESTAMP AS OF '2026-04-28 10:00:00';
```

### Change Data Feed (CDC pattern)

```sql
ALTER TABLE retail.orders SET TBLPROPERTIES (delta.enableChangeDataFeed = true);

SELECT * FROM table_changes('retail.orders', 5, 7);
-- _change_type: insert / update_preimage / update_postimage / delete
```

Streaming downstream consumers могут читать diff между версиями. Iceberg-аналог — `incremental_changes` в version >= 1.5, но менее зрелый.

## Iceberg vs Delta — пять критериев

| Критерий | Iceberg | Delta |
| --- | --- | --- |
| **Catalog** | REST/Glue/Hive/Hadoop | path-based + Unity Catalog (Databricks) |
| **Multi-engine** | Spark, Trino, Flink, DuckDB, Athena | Spark first; Trino/Flink через connectors, Athena поддержка ограничена |
| **OPTIMIZE** | `rewrite_data_files` | `OPTIMIZE [ZORDER BY]` |
| **CDC / Change feed** | `incremental_changes` (новое) | `Change Data Feed` (mature) |
| **Ecosystem** | Apache, vendor-neutral | Databricks-driven, OSS зрелый |

> [!abstract] Когда что выбирать
> - **Databricks managed** или сильно Spark-only стек → **Delta**.
> - Multi-engine (Spark пишет, Athena/Trino читают) → **Iceberg**.
> - Серьёзный CDC pipeline уже сегодня → **Delta** (CDF mature).
> - AWS-native + Glue Catalog в долгую → оба ок, но **Iceberg + Glue** становится default стандартом.

## Шаги

1. `templates/delta_demo.py` — поднимает Spark + Delta, делает Insert / Update / MERGE / OPTIMIZE / VACUUM.
2. Изучи `_delta_log/`: JSON commits, потом checkpoint после 10-го.
3. Включи Change Data Feed → читай `table_changes(...)`.
4. Сравни с Iceberg sandbox L07-08: что проще, что сложнее.

## Interactive scenario

> [!warning] Ситуация
> Команда мигрирует pipeline на AWS. Spark на EMR, Athena для аналитиков, dbt поверх. Чем выбрать table format?

> [!success]- Разбор
> **Iceberg.** Athena поддержка для Iceberg first-class (Athena v3), Glue Catalog нативно. Delta в Athena работает через manifest workaround, не во всех фичах. dbt-iceberg adapter существует, dbt-delta — для Spark/Databricks SQL only. Если бы стек был Databricks-only → Delta.

## AI prompts

> [!example] Format selection prompt
> "Стек: `[engines]`. Catalog: `[Glue/Hive/...]`. Use cases: `[CDC, batch, ad-hoc, ML feature store]`. Cardinality, table count, write QPS: `[...]`. Помоги выбрать Iceberg vs Delta. Покажи матрицу trade-off, аргументы за/против каждого. Где не имеет значения — скажи прямо."

## Quiz

См. [[quiz]] — 5 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## ADR

См. [[adr/adr-iceberg-vs-delta|ADR — Iceberg vs Delta для P6]].

## Project artifact

```
spark/delta-tables/
  create_orders.sql
  merge_corrections.sql
  optimize_zorder.sql
adr/0007-iceberg-vs-delta.md
```

## Exit criteria

- [ ] Запустил Delta lab и Iceberg lab — видишь разницу в metadata layout.
- [ ] Можешь объяснить пять критериев trade-off.
- [ ] Принял обоснованное решение для P6 (записал в ADR).

## Spaced repetition

- D1: повторить пять критериев.
- D7: написать MERGE на обоих форматах из памяти.
- D30: оценить с production эксперимента, какой format подошёл лучше.
