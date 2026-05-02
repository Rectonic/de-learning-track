# Sandbox — L08-02

```bash
pip install confluent-kafka
python templates/producer.py
```

Inspect:

```bash
docker exec -it retail360-kafka kafka-console-consumer.sh \
    --bootstrap-server localhost:9092 \
    --topic orders.events --from-beginning \
    --property print.key=true --property key.separator=" | "
```

Видишь key (user_id) и JSON value. Все события одного user_id попадают в одну partition (видно через partition= в delivery report).

## Acceptance

- [ ] 1000 сообщений flushed без ошибок.
- [ ] Sample 5 events одного user (ctrl+F по консоли) — все в одной partition.
- [ ] Consumer видит key + value через `print.key=true`.
- [ ] `kafka-ui` → orders.events → Messages показывает per-partition order.
- [ ] Понимаешь, что без `flush()` последний batch может потеряться.
