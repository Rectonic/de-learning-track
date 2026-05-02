# Sandbox — L08-05

Prereq: Kafka из L08-01, producer из L08-02 пишет в `orders.events`.

```bash
pip install pyspark==3.5.0
python templates/spark_consumer.py
```

Что увидишь:
- Каждые 5 сек console-output: `country | total | orders`.
- Каждые 30 сек новые Parquet файлы в `/tmp/retail360-spark/silver/orders/`.
- `/tmp/retail360-spark/checkpoints/orders/` хранит offsets и progress.

## Restart test

1. Останови script (Ctrl+C).
2. Перезапусти — увидишь "starting from committed offsets, no replay".
3. Если удалишь checkpoint директорию → перезапуск делает full replay (видно через дубли в Parquet).

## Acceptance

- [ ] Console показывает live aggregations.
- [ ] Parquet файлы появляются в silver/orders/.
- [ ] Restart с существующим checkpoint → нет дублей.
- [ ] Удаление checkpoint + restart → дубли (демонстрация).
- [ ] Понимаешь, что output mode `complete` нужен для aggregation в console.
