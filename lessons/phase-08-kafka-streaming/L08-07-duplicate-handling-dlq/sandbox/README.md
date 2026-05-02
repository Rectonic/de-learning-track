# Sandbox — L08-07

## Setup

```bash
docker exec retail360-kafka kafka-topics.sh --bootstrap-server localhost:9092 \
    --create --topic orders.dlq --partitions 1 --replication-factor 1
```

Producer должен иногда отдавать invalid records — добавь в L08-02 producer:

```python
if random.random() < 0.05:
    order["amount"] = -1   # negative
elif random.random() < 0.05:
    del order["order_id"]  # missing field
```

## DLQ pipeline

```bash
python templates/dlq.py
```

Что увидишь:
- Hood records → `/tmp/retail360-spark/silver/orders/`.
- Bad → topic `orders.dlq`. Inspect:

```bash
docker exec retail360-kafka kafka-console-consumer.sh \
    --bootstrap-server localhost:9092 --topic orders.dlq --from-beginning
# выводит JSON {payload, error, source_topic, source_partition, source_offset}
```

## Dedup pipeline

```bash
python templates/dedup.py
```

Можно симулировать дубли — повторно отправь те же сообщения:

```bash
python ../L08-02-producer-keys-partitions/sandbox/templates/producer.py
```

После dedup в `/tmp/retail360-spark/silver/orders-deduped/` → unique по order_id.

## Acceptance

- [ ] DLQ topic содержит bad records с полями payload + error.
- [ ] Silver path содержит только good records.
- [ ] Dedup pipeline убирает duplicates по order_id.
- [ ] Можешь объяснить, что watermark = 1 hour означает.
- [ ] Понимаешь, что idempotent sink (Iceberg MERGE) был бы лучше чем dedup state.
