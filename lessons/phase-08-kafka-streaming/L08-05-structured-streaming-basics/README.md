---
lesson_code: L08-05
phase: 8
order: 5
title: Spark Structured Streaming basics
duration_hours: 2.5
prerequisites: [L08-03, L07-01]
project: P8
artifacts: [spark_consumer.py]
tags: [spark, streaming, kafka, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Structured Streaming = "DataFrame API, но для бесконечного потока". Тот же `df.select/filter/groupBy`, но Spark поднимает micro-batches каждые N секунд (или continuous trigger). Для большинства DE-pipelines это достаточный streaming engine — не Flink, но и не нужно учить новую модель.

## Outcomes

После урока ты можешь:
1. Прочитать поток из Kafka в Spark и записать в Parquet/console.
2. Объяснить micro-batch vs continuous processing.
3. Использовать checkpoint для exactly-once delivery.
4. Знать output modes: append, update, complete.

## Prerequisites

- [[L08-03-consumer-groups|L08-03]] — Kafka consumer концепция.
- [[L07-01-pyspark-dataframe-baseline|L07-01]] — Spark baseline.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 8.

## Концепт

> [!abstract] Mental model
> Structured Streaming = unbounded DataFrame, который растёт при каждом trigger interval. Spark micro-batches (default 0 = as fast as possible). Для каждого batch применяется DataFrame plan (как в batch). Output append/update/complete + sink (Kafka, Parquet, Delta, console). Checkpoint директория хранит offsets + progress → exactly-once.

### Read from Kafka

```python
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StringType, DoubleType, LongType

spark = (SparkSession.builder.appName("retail360-stream").getOrCreate())

raw = (spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "orders.events")
    .option("startingOffsets", "earliest")  # для replay; latest для live
    .load())
```

`raw` имеет колонки: `key`, `value` (binary), `topic`, `partition`, `offset`, `timestamp`. Parse JSON value:

```python
schema = StructType().add("order_id", StringType()).add("user_id", StringType()) \
    .add("country", StringType()).add("amount", DoubleType()).add("ts", LongType())

orders = (raw
    .selectExpr("CAST(value AS STRING) AS json", "timestamp AS kafka_ts")
    .select(F.from_json("json", schema).alias("data"), "kafka_ts")
    .select("data.*", "kafka_ts"))
```

### Aggregation

```python
country_totals = (orders
    .groupBy("country")
    .agg(F.sum("amount").alias("total"), F.count("*").alias("orders")))
```

### Sink: console (для debug)

```python
q = (country_totals.writeStream
    .outputMode("complete")  # complete = пересчитать всю таблицу
    .format("console")
    .option("truncate", False)
    .trigger(processingTime="5 seconds")
    .start())
q.awaitTermination()
```

### Sink: Parquet (append)

```python
q = (orders.writeStream
    .outputMode("append")
    .format("parquet")
    .option("path", "/tmp/retail360/silver/orders/")
    .option("checkpointLocation", "/tmp/retail360/checkpoints/orders/")
    .trigger(processingTime="30 seconds")
    .start())
```

### Output modes

| Mode | Когда применим | Use case |
| --- | --- | --- |
| **append** | без агрегации, или с watermark | INSERT в Parquet/Delta |
| **update** | aggregations | upsert в Cassandra/JDBC |
| **complete** | aggregations с маленьким result | console preview, dashboard refresh |

### Checkpoint = lifeblood

Checkpoint хранит:
1. Kafka offsets, обработанные ranges.
2. State (для aggregations, joins).
3. Metadata о progress.

Без checkpoint при restart: либо replay с начала (duplicate), либо пропуск (loss). С checkpoint: ровно та же работа продолжается.

> [!warning] Checkpoint — write-once-per-stream
> Не используй один checkpoint dir для разных queries. Не удаляй checkpoint без понимания. Удаление → "fresh start" эффективно.

### Micro-batch vs continuous

- **Micro-batch (default)**: trigger every N seconds или as-fast-as-possible. Latency ~100ms–секунды. Robust, общедоступный.
- **Continuous (experimental)**: latency ~1ms, но ограниченный набор операций. Сейчас редко используется в production.

Для 95% use cases micro-batch правильный выбор.

## Шаги

1. Producer (L08-02) пишет в `orders.events`.
2. `templates/spark_consumer.py` читает, парсит JSON, агрегирует, пишет в console + Parquet.
3. Останови consumer, удали checkpoint → запусти заново → видишь replay с earliest.
4. С существующим checkpoint → возобновляет ровно с последнего committed offset.

## Interactive scenario

> [!warning] Ситуация
> Streaming job упал, перезапустили — но в Parquet появились дубли за последний час.

> [!success]- Разбор
> Скорее всего checkpoint потерян (диск перезалили, путь сменили, ручной rm). Без checkpoint Spark начинает с `startingOffsets=earliest` (если так настроено) — replay duplicates. Решения: 1) использовать idempotent sink (Delta/Iceberg + MERGE по primary key). 2) deduplication step в pipeline (`dropDuplicates(["order_id"], watermark)`). 3) checkpoint должен быть на надёжном FS (S3, не local /tmp).

## AI prompts

> [!example] Streaming design prompt
> "У меня source `[describe]`. Trigger interval `[seconds]`. Sink: `[Parquet/Delta/JDBC/console]`. Aggregations: `[yes/no, какие]`. Помоги: 1) output mode правильный. 2) trigger интервал. 3) checkpoint location strategy. 4) backpressure / watermark если нужны (см. L08-06)."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
streaming/spark_consumer.py
```

## Exit criteria

- [ ] Streaming job читает Kafka, пишет в Parquet с checkpoint.
- [ ] Понимаешь output modes (append vs update vs complete).
- [ ] Перезапуск с существующим checkpoint работает без дублей.
- [ ] Можешь объяснить micro-batch vs continuous trade-off.

## Spaced repetition

- D1: повторить output modes.
- D7: написать stream → Delta MERGE без шпаргалки.
- D30: бенчмарк micro-batch latency на разных trigger intervals.
