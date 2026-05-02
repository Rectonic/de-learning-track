# Sandbox — L08-01

```bash
docker compose up -d
# wait ~5 sec, потом
docker exec retail360-kafka kafka-topics.sh --bootstrap-server localhost:9092 \
    --create --topic orders.events --partitions 3 --replication-factor 1
docker exec retail360-kafka kafka-topics.sh --bootstrap-server localhost:9092 --list
```

Открой http://localhost:8080 → cluster `local` → Topics → `orders.events`.

End-to-end проверка:

```bash
# терминал A
docker exec -it retail360-kafka kafka-console-producer.sh \
    --bootstrap-server localhost:9092 --topic orders.events
# Введи: {"order_id":"o1","amount":42}

# терминал B
docker exec -it retail360-kafka kafka-console-consumer.sh \
    --bootstrap-server localhost:9092 --topic orders.events --from-beginning
# Должен напечатать сообщение
```

## Acceptance

- [ ] `docker compose up -d` поднимает Kafka + UI без ошибок.
- [ ] kafka-ui показывает topic `orders.events` с 3 partitions.
- [ ] Producer → Consumer end-to-end сообщение проходит.
- [ ] Понимаешь, что `KAFKA_CFG_PROCESS_ROLES=controller,broker` = single-node KRaft.
- [ ] `docker compose down -v` очищает volume.
