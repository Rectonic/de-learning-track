---
lesson_code: L08-06
phase: 8
order: 6
title: Watermark, late events, windows
duration_hours: 2.5
prerequisites: [L08-05]
project: P8
artifacts: [windowed_agg.py]
tags: [spark, streaming, watermark, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Streaming — это event time, не processing time. Сообщение могло быть создано на phone в 10:00 и приехать в Kafka в 10:15 (offline → reconnect). Если просто `groupBy(window)` без watermark → Spark будет хранить state бесконечно "на случай поздних". Watermark = "после такой задержки игнорируем поздние events". Без watermark — OOM. С watermark — корректная trade-off correctness vs memory.

## Outcomes

После урока ты можешь:
1. Отличать event time от processing time.
2. Использовать `window(eventTime, "5 minutes")` для tumbling windows.
3. Настроить watermark и понимать, как он чистит state.
4. Знать sliding и session windows и когда они применимы.

## Prerequisites

- [[L08-05-structured-streaming-basics|L08-05]] — Structured Streaming basics.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 8.

## Концепт

> [!abstract] Mental model
> **Event time** = когда событие произошло (timestamp в payload). **Processing time** = когда Spark получил его. Разница = задержка (lag). Watermark = `max(event_time) - tolerated_delay`. Spark не примет события с event_time < watermark. State старых windows очищается.

### Tumbling window

```python
windowed = (orders
    .withWatermark("event_ts", "10 minutes")
    .groupBy(F.window("event_ts", "5 minutes"), "country")
    .agg(F.sum("amount").alias("total"))
)
```

5-минутные окна, watermark = max(event_ts) - 10 min. Поздние события до 10 min опоздания учитываются, после — игнорируются.

> [!warning] Watermark trade-off
> Слишком короткий → теряем поздние events (correctness). Слишком длинный → state растёт долго (memory). Типичные значения: 5–30 min для retail, 1 hour+ для IoT с long network breaks.

### Sliding window

```python
F.window("event_ts", "10 minutes", "1 minute")
# 10-min window, slides каждую минуту → пересекающиеся
```

Use case: "rolling 10-min revenue per country" каждую минуту. State каждого event считается в нескольких windows.

### Session window (Spark 3.2+)

```python
F.session_window("event_ts", "5 minutes")
# собирает events в сессию, закрывает после 5 min неактивности
```

Use case: "click sessions per user" — длится пока интервал между events ≤ 5 min.

### Output mode для windowed

| Mode | Когда работает |
| --- | --- |
| **append** | окно "финализировалось" (event_time + windowDuration < watermark) |
| **update** | окно изменилось в этом batch |
| **complete** | вся таблица всех окон (память!) |

Для production sink — append: гарантия "окно больше не изменится". Для console preview — update.

### Late event handling

Без watermark поздние event'ы обновляют state бесконечно. С watermark:
- Late event с event_time >= watermark → принят, state обновляется.
- Late event с event_time < watermark → DROPPED (silent).

Для аудита: `df.observe(...)` или counter side metric — сколько dropped.

## Шаги

1. Producer пишет `event_ts` в payload (не Kafka timestamp).
2. `templates/windowed_agg.py` агрегирует 5-min tumbling по country.
3. Запусти late-event injector — отправь event с event_ts старше watermark → не учтётся.
4. Console output показывает только финализированные windows.

## Interactive scenario

> [!warning] Ситуация
> Streaming job растёт по памяти exponentially. Crash после 6 часов работы. Aggregation 1-min windows по `user_id`.

> [!success]- Разбор
> Скорее всего нет watermark или он слишком длинный. State хранит все window-keys forever. Fix: 1) добавить watermark = разумная допустимая задержка. 2) понизить cardinality keys (group by user_id × 1-min window — миллионы state entries). 3) увеличить trigger interval (меньше state churn). Если watermark есть, проверь max(processing_time - event_time) — может быть skew в paths.

## AI prompts

> [!example] Watermark sizing prompt
> "У меня stream `[describe]`, event_time = `[field]`. P99 latency между event и Kafka receipt = `[X minutes]`. State growth: `[ok/concerning]`. Помоги: 1) watermark threshold. 2) window duration. 3) output mode для sink. 4) если state растёт — где пересмотреть."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
streaming/windowed_agg.py
```

## Exit criteria

- [ ] Понимаешь event time vs processing time.
- [ ] Watermark работает: late event дроппится, state чистится.
- [ ] Знаешь tumbling/sliding/session — когда какой.
- [ ] Можешь объяснить append output mode для windowed aggregation.

## Spaced repetition

- D1: повторить tumbling vs sliding vs session.
- D7: написать session window для click-stream без шпаргалки.
- D30: оценить watermark для production stream с метриками задержки.
