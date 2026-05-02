# Sandbox — L08-04

Prereq: Kafka из L08-01 запущен.

```bash
# 1) поднять Schema Registry рядом с Kafka
docker compose -f templates/registry-compose.yml up -d

# 2) ждём пока поднимется (~10 сек)
curl -s http://localhost:8081/subjects   # → []

# 3) создать topic
docker exec retail360-kafka kafka-topics.sh --bootstrap-server localhost:9092 \
    --create --topic orders.events.avro --partitions 3 --replication-factor 1

# 4) producer регистрирует schema автоматически
pip install confluent-kafka[avro]
python templates/avro_producer.py

# 5) проверь зарегистрированный schema
curl -s http://localhost:8081/subjects
curl -s http://localhost:8081/subjects/orders.events.avro-value/versions/latest | python3 -m json.tool

# 6) consumer
python templates/avro_consumer.py
```

## Compatibility test

```bash
# попробовать ренейм amount → amount_usd → BACKWARD compat отклонит
curl -X POST -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  --data '{"schema":"{...}"}' \
  http://localhost:8081/subjects/orders.events.avro-value/versions
```

## Acceptance

- [ ] `/subjects` показывает `orders.events.avro-value`.
- [ ] `/subjects/orders.events.avro-value/versions/1` — твой schema.
- [ ] avro_producer пишет 50 сообщений без ошибок.
- [ ] avro_consumer читает и десериализует JSON-структуру обратно.
- [ ] Понимаешь, что 5-byte header (magic + schema_id) делает payload узнаваемым.
