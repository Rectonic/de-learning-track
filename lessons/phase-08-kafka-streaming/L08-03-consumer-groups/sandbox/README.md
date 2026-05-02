# Sandbox — L08-03

```bash
# 1) запустить consumer
python templates/consumer.py
```

В другом терминале:

```bash
# 2) запустить SECOND instance — увидишь rebalance
python templates/consumer.py
```

Останови instance #1 — instance #2 заберёт все 3 partitions.

Lag check:

```bash
docker exec retail360-kafka kafka-consumer-groups.sh \
    --bootstrap-server localhost:9092 \
    --describe --group retail360-orders-processor
```

## Acceptance

- [ ] 1 instance читает все 3 partitions.
- [ ] 2 instances делятся partitions (например 2 + 1).
- [ ] При остановке одного — rebalance в логах второго (видно "Rebalancing").
- [ ] `--describe` показывает lag = 0 после processing завершения.
- [ ] Понимаешь, что commit ПОСЛЕ `process()` = at-least-once.
