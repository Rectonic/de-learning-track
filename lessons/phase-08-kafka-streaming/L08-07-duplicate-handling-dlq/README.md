---
lesson_code: L08-07
phase: 8
order: 7
title: Duplicate handling и Dead-Letter Queue
duration_hours: 2
prerequisites: [L08-06]
project: P8
artifacts: [dlq.py, dedup.py]
tags: [kafka, dlq, idempotency, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> В streaming два неизбежных явления: **дубли** (at-least-once + retry) и **bad records** (parse failures, schema violations, business logic errors). Дубли убирают через dedup или idempotent sink. Bad records отправляют в **Dead-Letter Queue (DLQ)** — отдельный топик, чтобы main pipeline не стопал. Без обоих pipeline становится либо неаккуратным, либо хрупким.

## Outcomes

После урока ты можешь:
1. Написать dedup в Spark Streaming через `dropDuplicates(["id"], watermark)`.
2. Реализовать DLQ pattern: bad records → отдельный topic.
3. Решить, когда idempotent sink (Iceberg/Delta MERGE), а когда explicit dedup.
4. Не путать duplicate vs replay vs reprocess.

## Prerequisites

- [[L08-06-watermark-late-events|L08-06]] — watermark.
- [[L02-06-bad-records-quarantine|L02-06]] — quarantine pattern в batch.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 8.

## Концепт

> [!abstract] Mental model
> **Дубли** = одно и то же событие пришло >1 раза (producer retry, replay, downstream replay). Сначала: можно ли сделать sink идемпотентным (MERGE по primary key)? Если нет — `dropDuplicates(keys, watermark)` хранит state ID'ов в памяти Spark. Watermark обязателен — иначе state растёт бесконечно.

### Стратегия 1: idempotent sink (preferred)

```python
# Iceberg / Delta — MERGE по primary key
spark.sql("""
    MERGE INTO retail.orders AS t
    USING orders_batch AS s
    ON t.order_id = s.order_id
    WHEN MATCHED THEN UPDATE SET *
    WHEN NOT MATCHED THEN INSERT *
""")
```

Дубли просто перезаписывают — same data, same result. Никакого state в Spark. Это самый чистый подход. Используй его ПРЕЖДЕ ЧЕМ думать про dedup.

### Стратегия 2: dropDuplicates с watermark

```python
deduped = (orders
    .withWatermark("event_ts", "1 hour")
    .dropDuplicates(["order_id", "event_ts"])
)
```

Spark хранит set уникальных IDs **в пределах watermark window**. После watermark expires — ID забывается. Если duplicate приходит позже — будет считаться новым.

> [!warning] dropDuplicates — не магия
> 1) Watermark обязателен, иначе OOM. 2) Ключ должен быть стабильным (не producer timestamp). 3) Окно должно быть >= ожидаемого reorder/duplicate window.

### Стратегия 3: explicit application-level dedup

В DB / external store: `INSERT ... ON CONFLICT (id) DO NOTHING`. Stateless для Spark, but extra round-trip.

### Dead-Letter Queue pattern

```python
def process_record(json_str: str) -> tuple[dict | None, str | None]:
    try:
        record = json.loads(json_str)
        validate_schema(record)        # raises on bad
        return record, None
    except Exception as e:
        return None, str(e)

# Spark UDF:
process_udf = F.udf(process_record, ...)

processed = orders.withColumn("processed", process_udf("value"))

good = processed.where("processed.error IS NULL").select("processed.record.*")
bad  = processed.where("processed.error IS NOT NULL")

# good → silver layer
# bad → DLQ topic
(bad.selectExpr("CAST(NULL AS STRING) AS key",
                 "to_json(struct(*)) AS value")
    .writeStream.format("kafka")
    .option("topic", "orders.dlq")
    ...)
```

DLQ должна содержать: original message, error, timestamp, источник processing job. Periodic review команды debug → fix root cause → optionally replay из DLQ обратно в main.

### Дубль vs replay vs reprocess

| Термин | Что это | Источник |
| --- | --- | --- |
| **Дубль** | один event получен >1 раза | producer retry, network glitch |
| **Replay** | намеренное повторное чтение | new consumer, backfill |
| **Reprocess** | пересчёт всего pipeline | bug fix, schema change |

Дубль = bug-like, защищаемся idempotency. Replay/reprocess = feature, требуют durable raw + idempotent transformations.

## Шаги

1. `templates/dlq.py` — Spark stream читает `orders.events`, валидирует, плохие → `orders.dlq`, хорошие → silver Parquet.
2. Producer (модифицируй из L08-02) с шансом 5% генерит invalid record (отсутствует поле, негативный amount).
3. Запусти dlq.py → следи за обоими sink'ами + count records по типам.
4. `templates/dedup.py` — добавляет dropDuplicates на `order_id` + watermark.

## Interactive scenario

> [!warning] Ситуация
> Production stream дублирует ~5% сообщений. Источник — producer retry на flaky network. Sink — Postgres через JDBC.

> [!success]- Разбор
> Лучшее решение: idempotent sink. Postgres → `INSERT ... ON CONFLICT (order_id) DO UPDATE`. Не нужен Spark state. Альтернатива (если нельзя менять table): `dropDuplicates(["order_id"], watermark="1 hour")`. Watermark = больше чем producer retry timeout (обычно 1–10 min). Третий вариант — fix producer (`enable.idempotence=true`), но если уже дубли в топике — поздно.

## AI prompts

> [!example] Dedup design prompt
> "Stream `[describe]`. Дубль причина: `[producer retry / replay / reprocess]`. Sink: `[Iceberg/Delta/JDBC/...]`. Помоги: 1) idempotent sink возможен? 2) если нет — какой ключ для dropDuplicates. 3) watermark window. 4) DLQ нужен и какие categories errors отправлять туда."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
streaming/dlq.py
streaming/dedup.py
streaming/topics/orders_dlq.sh
```

## Exit criteria

- [ ] Понимаешь приоритет: idempotent sink > dropDuplicates > explicit DB dedup.
- [ ] DLQ работает: bad records отправляются в отдельный топик.
- [ ] Различаешь дубль / replay / reprocess.
- [ ] Знаешь, что watermark обязателен для dropDuplicates.

## Spaced repetition

- D1: повторить три стратегии dedup и приоритеты.
- D7: написать DLQ-pattern с нуля.
- D30: проверить production: где сейчас silent duplicate handling.
