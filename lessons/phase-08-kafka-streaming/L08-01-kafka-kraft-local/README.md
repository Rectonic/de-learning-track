---
lesson_code: L08-01
phase: 8
order: 1
title: Kafka в KRaft-режиме локально
duration_hours: 2
prerequisites: [L03-02]
project: P8
artifacts: [docker-compose.yml, kafka-ui]
tags: [kafka, kraft, streaming, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Kafka остаётся стандартом для real-time event pipelines в DE. До 2023 он требовал ZooKeeper — лишний компонент с отдельной координацией. KRaft (Kafka Raft) убирает ZooKeeper, broker сам ведёт metadata-quorum. Локальная установка теперь = 1 контейнер вместо 3. Для P8 streaming мы стартуем с минимального Kafka + UI.

## Outcomes

После урока ты можешь:
1. Поднять Kafka в KRaft-режиме одним docker-compose.
2. Создать топик через CLI и убедиться, что он есть в kafka-ui.
3. Объяснить разницу broker / topic / partition / offset.
4. Знать, чем KRaft отличается от ZooKeeper-режима и почему ZooKeeper уходит.

## Prerequisites

- [[L03-02-docker-compose-app-postgres-minio|L03-02]] — Docker Compose дисциплина.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 8.
- `02_PROJECT_CATALOG.md` → P8 Kafka streaming pipeline.

## Концепт

> [!abstract] Mental model
> **Kafka = distributed append-only log с topic'ами.** Producer пишет в топик, Kafka делит топик на partitions (для parallelism), Consumer группа читает с offset'ов. До KRaft brokers хранили metadata в ZooKeeper. KRaft = brokers сами поддерживают metadata через Raft consensus → меньше moving parts, быстрее старт, меньше операционка.

### KRaft в одну compose-строку

```yaml
services:
  kafka:
    image: bitnami/kafka:3.7
    ports:
      - "9092:9092"
    environment:
      - KAFKA_CFG_NODE_ID=0
      - KAFKA_CFG_PROCESS_ROLES=controller,broker
      - KAFKA_CFG_LISTENERS=PLAINTEXT://:9092,CONTROLLER://:9093
      - KAFKA_CFG_LISTENER_SECURITY_PROTOCOL_MAP=PLAINTEXT:PLAINTEXT,CONTROLLER:PLAINTEXT
      - KAFKA_CFG_ADVERTISED_LISTENERS=PLAINTEXT://localhost:9092
      - KAFKA_CFG_CONTROLLER_QUORUM_VOTERS=0@kafka:9093
      - KAFKA_CFG_CONTROLLER_LISTENER_NAMES=CONTROLLER
      - ALLOW_PLAINTEXT_LISTENER=yes

  kafka-ui:
    image: provectuslabs/kafka-ui:latest
    ports:
      - "8080:8080"
    environment:
      - KAFKA_CLUSTERS_0_NAME=local
      - KAFKA_CLUSTERS_0_BOOTSTRAPSERVERS=kafka:9092
    depends_on:
      - kafka
```

### Концепты

- **Broker** — процесс Kafka. Может быть 1 (dev), реально 3+ (prod).
- **Topic** — логическая категория сообщений (`orders.events`, `users.signups`).
- **Partition** — физическое разбиение топика. Параллелизм consumer'ов = min(partitions, consumers in group).
- **Offset** — позиция consumer'а в partition. Хранится в `__consumer_offsets` системном топике.
- **Replication factor** — копии каждой partition'и для отказоустойчивости. Локально = 1, prod = 3.

### KRaft vs ZooKeeper

| Аспект | ZooKeeper-mode | KRaft |
| --- | --- | --- |
| Компоненты | brokers + ZK ensemble | только brokers |
| Metadata | в ZK | в `__cluster_metadata` topic |
| Старт cluster | секунды | миллисекунды |
| Max partitions | ~200K | ~миллионы |
| Операционка | две системы | одна |

ZooKeeper-mode deprecated с Kafka 3.5, удалён в 4.0. Для всех новых проектов — KRaft.

### Базовые CLI

```bash
docker exec -it kafka kafka-topics.sh --bootstrap-server localhost:9092 \
  --create --topic orders.events --partitions 3 --replication-factor 1

docker exec -it kafka kafka-topics.sh --bootstrap-server localhost:9092 --list

docker exec -it kafka kafka-console-producer.sh \
  --bootstrap-server localhost:9092 --topic orders.events
> {"order_id":"o1","amount":42}
> ^D

docker exec -it kafka kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 --topic orders.events --from-beginning
```

## Шаги

1. `cd sandbox && docker compose up -d` — поднимает Kafka + kafka-ui.
2. Открой http://localhost:8080 — увидишь cluster `local` без топиков.
3. Создай топик `orders.events` через CLI (см. выше).
4. Refresh kafka-ui — увидишь `orders.events` с 3 partitions.
5. Через console-producer → console-consumer пройди end-to-end сообщение.

## Interactive scenario

> [!warning] Ситуация
> Команда инфраструктуры предлагает оставить ZooKeeper-кластер "потому что у нас уже работает". Что ответить?

> [!success]- Разбор
> 1) ZooKeeper deprecated в 3.5, удалён в 4.0 — миграция всё равно неизбежна.
> 2) KRaft быстрее в startup, меньше операционных компонентов, лучше масштабируется по числу partitions.
> 3) Стоимость миграции окупается уменьшением on-call (одна система вместо двух).
> 4) Confluent предоставляет ZK-to-KRaft migration tool, downtime минимальный.

## AI prompts

> [!example] Kafka topology design prompt
> "У меня use case: `[describe events: orders, clicks, IoT...]`. Volume: `[messages/sec]`. Подскажи: 1) сколько topic'ов и какие имена. 2) число partitions per topic (parallelism vs overhead). 3) replication factor (RF=3 vs RF=1). 4) retention (time или size). 5) compaction vs delete cleanup policy."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
streaming/docker-compose.yml          # Kafka KRaft + kafka-ui
streaming/topics/create_orders_events.sh
```

## Exit criteria

- [ ] Kafka KRaft поднимается одной командой.
- [ ] Создан топик `orders.events`, виден в kafka-ui.
- [ ] Console producer/consumer ходят end-to-end.
- [ ] Можешь объяснить broker / topic / partition / offset за 2 минуты.

## Spaced repetition

- D1: повторить partition vs replication factor.
- D7: пересоздать compose с нуля без шпаргалки.
- D30: сравнить compose с production-Confluent чартом — что отличается.
