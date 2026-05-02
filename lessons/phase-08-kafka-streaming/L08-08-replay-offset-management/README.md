---
lesson_code: L08-08
phase: 8
order: 8
title: Replay и offset management
duration_hours: 2
prerequisites: [L08-03]
project: P8
artifacts: [replay-stream.md, offset_tools.sh]
tags: [kafka, replay, offsets, runbook, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Когда что-то пошло не так — bug fixed, новый transformation, регуляторный backfill — нужно **replay** топик. Replay = manipulate consumer offsets (или checkpoints в Spark). Без понимания offsets ты либо переспрашиваешь, либо разрушительно reset'ишь production. Этот урок — runbook'ная половина streaming knowledge.

## Outcomes

После урока ты можешь:
1. Прочитать current offsets через `kafka-consumer-groups.sh --describe`.
2. Сделать `--reset-offsets` (`--to-earliest`, `--to-datetime`, `--to-offset`).
3. Replay из Spark Streaming через очистку checkpoint или `startingOffsets`.
4. Знать, когда offset reset безопасен, когда требуется dual-pipeline.

## Prerequisites

- [[L08-03-consumer-groups|L08-03]] — consumer groups + offsets.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 8.
- `06_WEEKLY_OPERATING_SYSTEM.md` → on-call runbooks.

## Концепт

> [!abstract] Mental model
> **Offset reset = "забудь, где я остановился, и начни отсюда".** Безопасно если: 1) consumer выключен, 2) sink идемпотентный или ты готов к дублям. Небезопасно: live consumer + non-idempotent sink. В Kafka offsets хранятся per consumer group. Reset группы A не трогает группу B.

### Просмотр offsets

```bash
kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
    --describe --group retail360-orders-processor
```

Колонки:
- `CURRENT-OFFSET` — где group сейчас.
- `LOG-END-OFFSET` — high watermark (конец log'а).
- `LAG` — разница.

### Reset offsets

```bash
# group должна быть offline (no active members)

# 1) к самому началу
kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
    --group retail360-orders-processor \
    --reset-offsets --to-earliest --topic orders.events --execute

# 2) к конкретному moment (event-time бы было лучше, но Kafka работает по wall-clock)
kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
    --group retail360-orders-processor \
    --reset-offsets --to-datetime "2026-04-25T10:00:00.000" \
    --topic orders.events --execute

# 3) к конкретному offset на partition
kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
    --group retail360-orders-processor \
    --reset-offsets --to-offset 1000 --topic orders.events:0 --execute

# 4) shift relative
kafka-consumer-groups.sh --bootstrap-server localhost:9092 \
    --group retail360-orders-processor \
    --reset-offsets --shift-by -1000 --topic orders.events --execute
```

### Spark Streaming — replay

Spark не использует Kafka consumer group для offset tracking. Он хранит свои offsets в **checkpoint**. Replay варианты:

1. **Удалить checkpoint** + `startingOffsets=earliest` → full replay (опасно для production state).
2. **Запустить параллельный pipeline** в новый sink (e.g. silver-v2) с новой checkpoint location → потом swap.
3. **`startingOffsets={"orders.events":{"0":1000,"1":1500}}`** → новый job стартует с конкретных offsets.

### Безопасный replay strategy (production)

1. Зафиксируй цель: какие partitions, диапазон offsets, чего ожидать на выходе.
2. Подними **второй streaming job** с другой checkpoint + другим sink path.
3. Run job на target диапазоне. Используй `startingOffsets` + `endingOffsets` для batch-style replay.
4. После validation — swap dashboards/dbt sources на новый sink.
5. Удали старый sink.

Это zero-downtime для consumers. Альтернатива — full reset live job — risk дублей и пропусков.

### Когда reset безопасен сразу

- Dev/staging.
- Idempotent sink (Iceberg/Delta MERGE по PK, Postgres ON CONFLICT).
- Acceptable дубли (e.g. metrics aggregation overwriting).
- Group выключена и downstream выдержит replay-storm.

### Когда reset опасен

- Non-idempotent sink (append к Parquet без dedup).
- External side effects (отправка email, payment, кеш в Redis).
- Lot of state в Spark dropDuplicates / aggregation — full replay перепишет state.

## Шаги

1. Producer заполняет `orders.events`.
2. Consumer (L08-03) читает up to current.
3. Останови consumer → `--reset-offsets --to-earliest`.
4. Запусти consumer → видишь, что весь топик читается заново.
5. В Spark — удали `/tmp/retail360-spark/checkpoints/orders/` → restart → full replay.

## Interactive scenario

> [!warning] Ситуация
> dbt model `fct_orders_daily` показал wrong data за вчерашний день (bug в transformation). Bug исправлен, нужно переcчитать только этот день. Sink — Parquet append, downstream — dbt incremental.

> [!success]- Разбор
> Выкатывать full replay опасно: дубли в Parquet. Подход:
> 1) Зафиксируй offset range за target day (kafka-consumer-groups.sh --to-datetime). Например, partition 0 offsets 1500..2300.
> 2) Подними **batch** Spark job с `startingOffsets` + `endingOffsets` на этот range. Sink в **temp** Parquet path.
> 3) Сравни row counts: старый Parquet за день X vs new. Должно быть ≈ ровно столько строк.
> 4) Замени Parquet partition `order_date=X` (overwrite single partition) или MERGE в Iceberg/Delta.
> 5) Re-run dbt incremental с `--full-refresh` for fct_orders_daily если нужно.

## AI prompts

> [!example] Replay runbook prompt
> "Нужен replay `[topic, дата/диапазон]`. Sink: `[type]`. Идемпотентный: `[yes/no]`. Помоги составить step-by-step runbook: 1) определить offset range. 2) safe replay strategy (live reset vs parallel job). 3) validation checks. 4) rollback план если replay создаст дубли."

## Quiz

См. [[quiz]] — 5 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
streaming/runbooks/replay-stream.md
streaming/scripts/offset_tools.sh
```

## Exit criteria

- [ ] Можешь читать lag и offsets через CLI.
- [ ] Знаешь 4 формы `--reset-offsets`.
- [ ] Спишешь production replay без дублей через parallel job.
- [ ] Понимаешь Spark checkpoint vs Kafka group offsets.

## Spaced repetition

- D1: повторить 4 формы reset-offsets.
- D7: написать replay runbook для конкретного use case.
- D30: simulate production incident — replay last hour без дублей.
