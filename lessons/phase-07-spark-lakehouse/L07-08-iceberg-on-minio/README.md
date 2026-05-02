---
lesson_code: L07-08
phase: 7
order: 8
title: Iceberg на MinIO с Spark
duration_hours: 2.5
prerequisites: [L07-01, L04-08]
project: P6
artifacts: [iceberg-tables/, adr-iceberg.md]
tags: [spark, iceberg, lakehouse, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Parquet-в-S3 не table — нет ACID, schema evolution через миграции, partition rewrite разрушителен. Iceberg добавляет MVCC слой на тех же Parquet-файлах: snapshot isolation, hidden partitioning, time travel, schema evolution без миграций. Это переход от "data lake" к "lakehouse".

## Outcomes

После урока ты можешь:
1. Поднять Iceberg + Spark + MinIO локально и создать таблицу.
2. Объяснить три уровня metadata (snapshot → manifest list → manifest → data file).
3. Использовать `MERGE INTO`, schema evolution (`ADD COLUMN`), time travel (`AS OF`).
4. Понимать hidden partitioning vs Hive-style.
5. Знать, когда Iceberg, а когда Delta (см. L07-09).

## Prerequisites

- [[L07-01-pyspark-dataframe-baseline|L07-01]] — Spark baseline.
- [[L04-08-duckdb-as-local-athena|L04-08]] — query engines поверх object store.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 7.
- `02_PROJECT_CATALOG.md` → P6 Lakehouse foundation.

## Концепт

> [!abstract] Mental model
> Iceberg = три уровня metadata поверх обычных Parquet-файлов.
> - **Snapshot** = указатель "как выглядит таблица сейчас". Каждый commit = новый snapshot.
> - **Manifest list** = список manifest'ов snapshot'а (по партициям).
> - **Manifest** = список data file'ов с min/max-stats.
> - **Data files** = обычные Parquet.
> Reader читает snapshot → manifest list → manifest → знает min/max каждого файла → читает только нужные. Никакой listFiles по S3.

### Spark + Iceberg setup

```python
spark = (SparkSession.builder
    .appName("iceberg-lab")
    .config("spark.jars.packages",
        "org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.0,"
        "org.apache.hadoop:hadoop-aws:3.3.4")
    .config("spark.sql.extensions",
        "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    .config("spark.sql.catalog.local", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.local.type", "hadoop")
    .config("spark.sql.catalog.local.warehouse", "s3a://retail360/iceberg")
    .config("spark.hadoop.fs.s3a.endpoint", "http://localhost:9000")
    .config("spark.hadoop.fs.s3a.access.key", "minio")
    .config("spark.hadoop.fs.s3a.secret.key", "minio12345")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .getOrCreate())
```

### Создание таблицы и загрузка

```sql
CREATE TABLE local.retail.orders (
    order_id    STRING,
    user_id     STRING,
    amount      DOUBLE,
    order_ts    TIMESTAMP,
    country     STRING
) USING iceberg
PARTITIONED BY (days(order_ts), country);
```

`days(order_ts)` — **hidden partitioning**. Не нужно создавать колонку `order_date` руками; Iceberg сам кладёт rows в правильную partition'у на основе `order_ts`. Filter `WHERE order_ts >= '2026-04-15'` работает БЕЗ explicit partition column в WHERE — pruning через partition transform.

### MERGE INTO для upsert (CDC pattern)

```sql
MERGE INTO local.retail.orders AS t
USING (SELECT * FROM updates) AS s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET t.amount = s.amount, t.order_ts = s.order_ts
WHEN NOT MATCHED THEN INSERT *;
```

Атомарно, snapshot isolation. Никаких "race condition при overwrite".

### Schema evolution

```sql
ALTER TABLE local.retail.orders ADD COLUMN payment_method STRING;
ALTER TABLE local.retail.orders DROP COLUMN deprecated_field;
ALTER TABLE local.retail.orders RENAME COLUMN amount TO amount_usd;
```

Старые snapshot читают старую schema. Никаких миграций data files.

### Time travel

```sql
-- Как было час назад
SELECT * FROM local.retail.orders TIMESTAMP AS OF '2026-04-28 14:00:00';

-- Конкретный snapshot
SELECT * FROM local.retail.orders VERSION AS OF 1234567890;
```

Полезно для debug ("когда сломалось?") и rollback.

### Compaction

```sql
CALL local.system.rewrite_data_files(
    table => 'retail.orders',
    strategy => 'binpack',
    options => map('target-file-size-bytes', '536870912')
);
```

Один SQL → партиции переписаны в файлы по 512MB. Atomic, новый snapshot.

## Шаги

1. `templates/iceberg_demo.py` — поднимает SparkSession с Iceberg, создаёт таблицу, делает несколько commits.
2. Проверь `s3a://retail360/iceberg/retail/orders/metadata/` — увидишь `vXX.metadata.json`, `*.avro` (manifest list), и data files.
3. Сделай `MERGE` дважды — увидишь два snapshot'а в `SHOW TBLPROPERTIES`.
4. Time travel: `SELECT ... VERSION AS OF first_snapshot_id`.
5. Schema evolution: `ADD COLUMN`, повторный insert, чтение старого snapshot'а.

## Interactive scenario

> [!warning] Ситуация
> Хочешь хранить facts таблицу 3 года, ежедневный insert + случайные corrections старых записей. Партиционирование по дате. Какой format?

> [!success]- Разбор
> **Iceberg.** Причины:
> 1) MVCC + `MERGE INTO` для corrections без partition rewrite.
> 2) Hidden partitioning (`days(ts)`) → reader не зависит от формы partition column в WHERE.
> 3) Time travel для аудита ("какие записи я изменил вчера").
> 4) Schema evolution без рекомпиляции data.
> 5) Compaction через `rewrite_data_files` без блокировок.
> Plain Parquet не справится: race conditions при concurrent corrections, нет snapshot isolation.

## AI prompts

> [!example] Iceberg-vs-plain-parquet prompt
> "У меня dataset `[describe]`. Партиционирован `[scheme]`. Use cases: `[list]`. Помоги решить: 1) хватит ли plain Parquet (когда хватает). 2) если Iceberg — какая partition strategy (hidden partitioning expr). 3) compaction policy (target size, расписание)."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 7 карточек.

## External repos

См. [[external-repos]].

## ADR

См. [[adr/adr-iceberg|ADR — Iceberg для P6 Lakehouse]].

## Project artifact

```
spark/iceberg-tables/
  create_orders.sql
  merge_corrections.sql
  rewrite_compact.sql
adr/0006-iceberg-vs-plain-parquet.md
```

## Exit criteria

- [ ] Поднял Iceberg на MinIO, создал таблицу, сделал MERGE.
- [ ] Можешь объяснить три уровня metadata.
- [ ] Понимаешь hidden partitioning через partition transforms.
- [ ] Time travel и schema evolution работают вживую.

## Spaced repetition

- D1: повторить metadata layers.
- D7: написать `rewrite_data_files` job.
- D30: сравнить с Delta после L07-09 — выбрать для P6.
