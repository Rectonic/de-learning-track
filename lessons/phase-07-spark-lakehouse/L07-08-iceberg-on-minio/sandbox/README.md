# Sandbox — L07-08

## Prereq

```bash
docker compose -f _shared/docker-compose-base.yml up -d minio
# создай bucket retail360 через MinIO console (http://localhost:9001)
```

## Запуск

```bash
python templates/iceberg_demo.py
```

Скрипт:
1. Поднимает Spark 3.5 с Iceberg 1.5 + S3A connector.
2. Создаёт namespace `local.retail` и таблицу `orders` (`PARTITIONED BY days(order_ts), country`).
3. Insert (snapshot 1) → MERGE corrections (snapshot 2) → ADD COLUMN + insert (snapshot 3).
4. Печатает `history`, `snapshots`, текущее состояние таблицы.
5. Time travel в первый snapshot.

## Acceptance

- [ ] В MinIO видишь `retail360/iceberg/retail/orders/metadata/v*.metadata.json` (3+ версии).
- [ ] `SHOW TABLES IN local.retail` возвращает `orders`.
- [ ] `SELECT * FROM local.retail.orders.history` показывает 3 snapshot'а.
- [ ] Time travel в первый snapshot возвращает 3 строки (без o4 и o5).
- [ ] Понимаешь, как Iceberg хранит metadata vs Hive (нет partition колонки `order_date`).
