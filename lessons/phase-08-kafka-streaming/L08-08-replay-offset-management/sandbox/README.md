# Sandbox — L08-08

## Setup

Используем кластер из L08-01 + producer/consumer из L08-02/L08-03. Скрипт `templates/offset_tools.sh` — wrapper над `kafka-consumer-groups.sh` с дефолтным `--dry-run`.

```bash
chmod +x templates/offset_tools.sh
docker cp templates/offset_tools.sh retail360-kafka:/tmp/
```

## Эксперимент 1 — read и lag

1. Producer (L08-02) пусть крутится 30 сек.
2. Consumer (L08-03) обработай ~50 сообщений, останови (Ctrl+C).
3. ```bash
   docker exec retail360-kafka /tmp/offset_tools.sh describe
   ```
   Зафиксируй `CURRENT-OFFSET`, `LOG-END-OFFSET`, `LAG`.

## Эксперимент 2 — reset к earliest

1. Group должна быть offline (consumer выключен).
2. Dry-run: `docker exec retail360-kafka /tmp/offset_tools.sh reset-earliest`. Проверь diff.
3. Замени `--dry-run` на `--execute` (или вызови команду напрямую).
4. Запусти consumer заново → видишь, что весь топик читается с начала.

## Эксперимент 3 — reset к datetime

1. Запомни UTC время «до» и «после» 30-секундного producer-окна.
2. ```bash
   docker exec retail360-kafka /tmp/offset_tools.sh reset-datetime "2026-04-28T12:00:00.000"
   ```
3. После `--execute` consumer прочитает только сообщения после указанного timestamp.

## Эксперимент 4 — Spark replay через delete checkpoint

1. Запусти `python L08-05-structured-streaming-basics/sandbox/templates/spark_consumer.py` — увидишь output.
2. Останови Spark (Ctrl+C).
3. ```bash
   rm -rf /tmp/retail360-spark/checkpoints/streaming-basic/
   ```
4. Restart job → читает с `earliest`, full replay. Сравни row counts в Parquet sink (можно ожидать дубли — это и есть failure mode без idempotent sink).

## Эксперимент 5 — startingOffsets JSON

1. Получи min/max offsets: `docker exec retail360-kafka /tmp/offset_tools.sh topic-offsets`.
2. Создай batch Spark job с:
   ```python
   spark.read.format("kafka") \
       .option("kafka.bootstrap.servers", "localhost:9092") \
       .option("subscribe", "orders.events") \
       .option("startingOffsets", '{"orders.events":{"0":100}}') \
       .option("endingOffsets",   '{"orders.events":{"0":200}}') \
       .load()
   ```
3. Прочитал ровно 100 сообщений? Это шаблон production replay.

## Acceptance

- [ ] Можешь читать offsets/lag через `--describe`.
- [ ] Сделал хотя бы один `--reset-offsets` и подтвердил эффект на consumer.
- [ ] Понял, что reset через kafka CLI не влияет на Spark Streaming job.
- [ ] Сделал full replay в Spark через удаление checkpoint.
- [ ] Сделал bounded batch read с `startingOffsets`/`endingOffsets`.
- [ ] Можешь объяснить, почему parallel pipeline безопаснее full reset для production.
