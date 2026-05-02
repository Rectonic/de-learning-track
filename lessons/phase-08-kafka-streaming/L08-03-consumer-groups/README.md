---
lesson_code: L08-03
phase: 8
order: 3
title: Consumer и consumer groups
duration_hours: 1.5
prerequisites: [L08-02]
project: P8
artifacts: [consumer.py]
tags: [kafka, consumer, consumer-groups, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Consumer — другая половина correctness. Кто-то теряет сообщения из-за `auto.offset.reset=latest` без commit'а, кто-то задваивает из-за `enable.auto.commit=true` при upstream падении. Consumer group balances partitions между instances. Понимая offset commit'ы, rebalancing и at-least-once семантику, ты поймёшь любую "consumer drama" в продакшене.

## Outcomes

После урока ты можешь:
1. Написать Python consumer с manual commit (at-least-once).
2. Объяснить consumer group rebalancing.
3. Знать разницу `auto.offset.reset` = `earliest` vs `latest`.
4. Распознать lag и причины (slow processing, partition skew).

## Prerequisites

- [[L08-02-producer-keys-partitions|L08-02]] — Producer.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 8.

## Концепт

> [!abstract] Mental model
> Consumer group = "кто-то один из этой группы должен прочитать каждое сообщение". Kafka раздаёт partitions между members группы (обычно один-в-один, max parallelism = num_partitions). Каждый consumer хранит offset (последний прочитанный + 1) в `__consumer_offsets`. **Commit offset = "я обработал, не показывай заново"**.

### Минимальный consumer

```python
from confluent_kafka import Consumer

c = Consumer({
    "bootstrap.servers": "localhost:9092",
    "group.id": "retail360-orders-processor",
    "auto.offset.reset": "earliest",      # читать с начала, если group новая
    "enable.auto.commit": False,          # commit вручную
    "isolation.level": "read_committed",  # только закоммиченные транзакции
})
c.subscribe(["orders.events"])

while True:
    msg = c.poll(1.0)
    if msg is None: continue
    if msg.error(): raise RuntimeError(msg.error())

    process(msg.value())     # делаем работу
    c.commit(msg, asynchronous=False)  # commit ПОСЛЕ работы
```

Порядок критичен. Если commit ДО `process()` → at-most-once (можешь потерять при падении). После `process()` → at-least-once (можешь задвоить при падении). **At-least-once + idempotent processing = exactly-once-effectively.**

### Consumer group rebalancing

Когда меняется состав группы (new instance, scale up, instance dies):
1. **Stop the world**: все consumers останавливаются.
2. Group coordinator (один из broker'ов) переназначает partitions.
3. Consumers возобновляют работу с новых partitions.

Время rebalancing: 1–10 секунд для маленьких групп, может быть минуты для больших. С Kafka 3.0+ можно использовать **incremental cooperative rebalancing** — частичный rebalance без полной остановки.

### auto.offset.reset

| Значение | Когда применяется | Use case |
| --- | --- | --- |
| `earliest` | новая group или offset потерян | analytical replay, dev |
| `latest` | новая group или offset потерян | live monitoring, alerts |
| `none` | новая group → exception | strict — никогда не удалять offsets |

Anti-pattern: dev-консуmer с `auto.offset.reset=latest` и `auto.commit=true` пропускает сообщения, потому что после рестарта offset уже sequenced дальше fresh продукции.

### Consumer lag

Lag = high_watermark - current_offset. Сколько сообщений ждут consumption.

- `kafka-consumer-groups.sh --describe --group <id>` показывает per-partition lag.
- kafka-ui → Consumer groups → lag column.
- Production: alert если lag растёт без отката (consumer не успевает).

### Causes of lag

1. **Slow processing**: одно сообщение занимает >10ms, throughput < producer rate.
2. **Partition skew**: один key горячий (см. L07-04 skew), один partition perevarivает гораздо больше.
3. **Consumer недостаточно**: scale up до min(partitions, throughput needed).

## Шаги

1. `templates/consumer.py` — читает `orders.events` группой `retail360-orders-processor`.
2. Запусти 2 instance параллельно — увидишь, что rebalanced (3 partitions / 2 consumers = один консумер берёт 2, другой 1).
3. Останови один — rebalance, второй взял все 3 partitions.
4. `kafka-consumer-groups.sh --describe` — увидишь lag.

## Interactive scenario

> [!warning] Ситуация
> Production consumer внезапно стал терять сообщения после deploy. До deploy всё работало.

> [!success]- Разбор
> Проверь: 1) изменился ли `group.id` (новая group → `auto.offset.reset` решает откуда читать). 2) если `latest` + новая группа → пропускает все pending сообщения. Fix: вернуть старый group.id или explicitly seek to earliest. 3) или: `enable.auto.commit=true` + быстрый restart loop → committed offset продвинулся, но process не отработал.

## AI prompts

> [!example] Consumer audit prompt
> "Вот мой consumer config: `[paste]`. Симптомы: `[loss/duplicates/lag]`. Помоги: 1) auto.offset.reset правильный. 2) commit стратегия (manual/auto, sync/async). 3) isolation.level. 4) ожидаемое количество members в группе vs partitions."

## Quiz

См. [[quiz]] — 5 вопросов.

## Anki

См. [[anki|anki.csv]] — 5 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
streaming/consumer.py
```

## Exit criteria

- [ ] Consumer работает с manual commit (at-least-once).
- [ ] Видел rebalancing вживую при добавлении/удалении instance.
- [ ] Можешь объяснить разницу earliest/latest/none.
- [ ] Знаешь, что lag = high_watermark - current_offset.

## Spaced repetition

- D1: повторить commit стратегии (auto vs manual, before vs after process).
- D7: написать consumer с manual seek на конкретный offset.
- D30: прочитать KIP-429 cooperative rebalancing.
