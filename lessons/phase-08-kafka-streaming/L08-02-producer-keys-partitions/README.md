---
lesson_code: L08-02
phase: 8
order: 2
title: Producer — ключи, partitions, ordering
duration_hours: 2
prerequisites: [L08-01]
project: P8
artifacts: [producer.py]
tags: [kafka, producer, ordering, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Producer — половина correctness в Kafka. Ключ определяет partition, partition определяет ordering. Без ключа ordering глобально не гарантирован. Acks определяют durability vs latency. `enable.idempotence=true` гарантирует exactly-once-on-producer-side. Понимая эти 4 параметра, ты не получишь "duplicates", "wrong order", "lost messages" в продакшене.

## Outcomes

После урока ты можешь:
1. Написать Python producer с правильным ключом.
2. Объяснить, как ключ выбирает partition (hash modulo).
3. Настроить `acks`, `enable.idempotence`, `retries`, `linger.ms` под use case.
4. Понимать, почему ordering гарантирован только в пределах partition.

## Prerequisites

- [[L08-01-kafka-kraft-local|L08-01]] — Kafka локально.
- [[L02-01-typing-pathlib-logging|L02-01]] — Python baseline.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 8.

## Концепт

> [!abstract] Mental model
> Без ключа сообщение идёт в случайную partition (round-robin). С ключом → `hash(key) % num_partitions` → одна и та же partition для одного key. Все события одного `user_id` попадают в одну partition → ordering для этого user'а гарантирован. Глобального ordering у Kafka нет — это feature, не баг.

### Producer config — четыре главных параметра

| Параметр | Default | Что значит | Когда менять |
| --- | --- | --- | --- |
| `acks` | `all` (3.0+) | сколько replica подтверждают | оставь `all` для durability |
| `enable.idempotence` | `true` (3.0+) | дедупликация на retry | оставь true почти всегда |
| `retries` | `Integer.MAX_VALUE` | сколько раз повторить | оставь high, лимит через `delivery.timeout.ms` |
| `linger.ms` | `0` | сколько ждать чтобы batch'ить | 5–50ms для throughput, 0 для latency |

### Producer на Python (confluent-kafka)

```python
from confluent_kafka import Producer

p = Producer({
    "bootstrap.servers": "localhost:9092",
    "client.id": "retail360-orders-producer",
    "acks": "all",
    "enable.idempotence": True,
    "linger.ms": 20,
    "compression.type": "zstd",
})

def delivery_report(err, msg):
    if err:
        print(f"ERROR: {err}")
    else:
        print(f"OK: topic={msg.topic()} partition={msg.partition()} offset={msg.offset()}")

for order in orders:
    p.produce(
        topic="orders.events",
        key=order["user_id"].encode("utf-8"),     # ordering per user
        value=json.dumps(order).encode("utf-8"),
        on_delivery=delivery_report,
    )
    p.poll(0)  # serve callbacks

p.flush()  # обязательно перед exit
```

### Почему ключ — это контракт ordering

1. Все события `user_id=u1` → partition 7.
2. Consumer читает partition 7 в order offset'ов.
3. → события `u1` приходят в порядке записи.

Без ключа: события `u1` могут попасть в разные partition → разные consumers → разный order.

> [!warning] Anti-pattern
> Использовать `order_id` как key, если хочешь ordering per-user. `order_id` уникален → каждый order в свою partition → ordering нет. Ключ должен быть **группирующим** атрибутом.

### Idempotent producer

С `enable.idempotence=true` producer добавляет sequence numbers и `producer_id`. Если retry дублирует сообщение, broker дедуплицирует. Гарантия: exactly-once **в пределах одной producer session** для одного partition.

### Когда linger.ms > 0

- Throughput > latency: batch'инг 20ms даёт 10x throughput, 20ms доп. delay.
- IoT / clicks: тысячи мелких сообщений в секунду — linger обязательно.
- Финансовые транзакции low-volume: linger=0 для минимальной latency.

## Шаги

1. `templates/producer.py` — посылает 1000 orders с ключом `user_id`.
2. `kafka-console-consumer.sh` с `--property print.key=true` → видишь key + value.
3. Запусти 2 раза одинаковую команду — с idempotence=true дублей не будет в broker.
4. Меняй `linger.ms` от 0 до 100 → следи за through и delivery report rates.

## Interactive scenario

> [!warning] Ситуация
> Команда жалуется: "events `user_id=u42` приходят в неправильном порядке". Producer был написан без ключа.

> [!success]- Разбор
> Без key события распределены round-robin → разные partitions → consumers читают independently без cross-partition ordering. Fix: добавь `key=user_id`. Все будущие события `u42` пойдут в одну partition. Старые события (уже в "wrong" partitions) переписать нельзя — либо backfill, либо смириться. **Вывод:** ordering-by-key — design-time decision, не runtime.

## AI prompts

> [!example] Producer audit prompt
> "Вот мой producer config: `[paste]`. Я пишу `[event type]`, ключ `[key]`. Помоги: 1) правильный ли key для нужного ordering. 2) acks/idempotence/retries — правильные ли. 3) compression+linger — оптимальны для use case. 4) error handling корректен."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
streaming/producer.py
```

## Exit criteria

- [ ] Producer работает с правильным ключом для нужного ordering.
- [ ] Понимаешь acks=all + enable.idempotence=true = безопасный default.
- [ ] Можешь объяснить, почему ordering только per-partition.
- [ ] Использовал `flush()` перед exit.

## Spaced repetition

- D1: повторить четыре главных config'а.
- D7: написать producer с нуля без шпаргалки.
- D30: прочитать confluent-kafka-python source для `produce()`.
