---
lesson_code: L08-04
phase: 8
order: 4
title: Schema Registry и Avro/JSON Schema
duration_hours: 2
prerequisites: [L08-02]
project: P8
artifacts: [event.avsc, registry-compose.yml]
tags: [kafka, schema-registry, avro, contracts, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Без schema enforcement Kafka превращается в "JSON garbage stream". Через 6 месяцев consumer ломается на новом поле `null`, на ренейме, на удалении. Schema Registry — централизованный контракт между producer и consumer + правила совместимости (BACKWARD/FORWARD/FULL). Это переход от "schema-on-read" к "schema-on-write".

## Outcomes

После урока ты можешь:
1. Поднять Confluent Schema Registry рядом с Kafka.
2. Зарегистрировать Avro schema и описать `subject` naming strategy.
3. Объяснить compatibility levels (BACKWARD, FORWARD, FULL, NONE).
4. Знать, когда выбрать Avro, когда JSON Schema, когда Protobuf.

## Prerequisites

- [[L08-02-producer-keys-partitions|L08-02]] — Producer baseline.
- [[L02-09-schema-drift-detection|L02-09]] — schema drift гипотезы.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 8.

## Концепт

> [!abstract] Mental model
> Schema Registry хранит schemas с monotonically increasing IDs. Producer сериализует payload + 5-byte header (magic byte + schema_id) → Kafka. Consumer читает header → достаёт schema из registry (с кэшем) → десериализует. **Compatibility check на регистрации** запрещает breaking changes.

### Compatibility levels (Confluent)

| Level | Что разрешает | Кто читает старые данные |
| --- | --- | --- |
| **BACKWARD** | новый schema читает старые данные | new consumer | старые producer + новые consumer |
| **FORWARD** | старый schema читает новые данные | old consumer | новые producer + старые consumer |
| **FULL** | оба | оба | strict |
| **NONE** | ничего не enforced | — | антипаттерн |

Default в Confluent = BACKWARD. Это то, что нужно в 80% случаев: ты деплоишь новых consumers ДО новых producers (consumer должен уметь читать старое).

### Avro schema example

```json
{
  "type": "record",
  "name": "OrderEvent",
  "namespace": "retail360.orders",
  "fields": [
    {"name": "order_id", "type": "string"},
    {"name": "user_id", "type": "string"},
    {"name": "country", "type": "string"},
    {"name": "amount", "type": "double"},
    {"name": "ts", "type": "long", "logicalType": "timestamp-millis"}
  ]
}
```

### Subject naming strategies

| Strategy | Subject | Use case |
| --- | --- | --- |
| **TopicNameStrategy** (default) | `<topic>-value` | один schema per topic |
| TopicRecordNameStrategy | `<topic>-<RecordName>` | multi-event topic с union types |
| RecordNameStrategy | `<RecordName>` | один schema reused across topics |

Default отлично для ~80% случаев. Multi-event требует продумать union type.

### Avro vs JSON Schema vs Protobuf

| Format | Размер | Эволюция | Tooling | Когда |
| --- | --- | --- | --- | --- |
| **Avro** | компактный binary | мощная, в schema | сильный JVM ecosystem, ok Python | Kafka default |
| **JSON Schema** | толстый | основная | universal | если нужна human-readable |
| **Protobuf** | компактный | сильная (numbered fields) | gRPC | межсервисная RPC + Kafka |

Для Kafka-pipeline'а Avro = sweet spot. Protobuf если уже используется в gRPC. JSON Schema если важна читаемость в kafka-ui.

### Confluent Schema Registry в compose

```yaml
schema-registry:
  image: confluentinc/cp-schema-registry:7.6.0
  ports: ["8081:8081"]
  environment:
    SCHEMA_REGISTRY_HOST_NAME: "schema-registry"
    SCHEMA_REGISTRY_KAFKASTORE_BOOTSTRAP_SERVERS: "PLAINTEXT://kafka:9092"
    SCHEMA_REGISTRY_LISTENERS: "http://0.0.0.0:8081"
  depends_on: [kafka]
```

### Producer + Avro в Python

```python
from confluent_kafka.serialization import StringSerializer
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroSerializer

sr = SchemaRegistryClient({"url": "http://localhost:8081"})

with open("event.avsc") as f:
    schema_str = f.read()

avro_ser = AvroSerializer(sr, schema_str, lambda obj, ctx: obj)

producer.produce(
    topic="orders.events",
    key=user.encode(),
    value=avro_ser(order, SerializationContext("orders.events", MessageField.VALUE)),
)
```

## Шаги

1. `templates/registry-compose.yml` — добавляет schema-registry рядом с Kafka из L08-01.
2. POST `event.avsc` в `/subjects/orders.events-value/versions`.
3. Producer пишет Avro-encoded message (`templates/avro_producer.py`).
4. Consumer читает Avro (`templates/avro_consumer.py`).
5. Попробуй ренеймить поле в schema → registry отклонит при BACKWARD compatibility.

## Interactive scenario

> [!warning] Ситуация
> Команда хочет ренейминг `amount` → `amount_usd` в OrderEvent schema. Что произойдёт при попытке зарегистрировать новый schema?

> [!success]- Разбор
> При BACKWARD compatibility (default): ренейм = breaking change (старые consumers ждут `amount`, новые отдают `amount_usd`). Registry отклонит. Решения: 1) добавь поле `amount_usd` рядом с deprecated `amount` (FULL compat). 2) Bump major version → новая subject (явная миграция). 3) Aliases в Avro: `{"name":"amount_usd", "aliases":["amount"]}`.

## AI prompts

> [!example] Schema design prompt
> "Вот текущий schema: `[paste]`. Хочу изменить: `[describe change]`. Помоги: 1) BACKWARD/FORWARD/FULL — какой compatibility выживет. 2) если breaking — план миграции (deprecate-field или major version bump). 3) альтернативы (aliases, default values, optional fields)."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
streaming/schema/event.avsc
streaming/schema/registry-compose.yml
streaming/avro_producer.py
streaming/avro_consumer.py
```

## Exit criteria

- [ ] Поднял schema-registry, зарегистрировал Avro schema.
- [ ] Producer пишет Avro-encoded, consumer читает.
- [ ] Понимаешь BACKWARD/FORWARD/FULL/NONE.
- [ ] Можешь объяснить subject naming strategies.

## Spaced repetition

- D1: повторить compatibility levels.
- D7: написать schema evolution: optional field, alias, type widening.
- D30: оценить миграцию production schema на FULL compat.
