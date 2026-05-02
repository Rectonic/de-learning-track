# Sandbox — L08-06

Prereq: Kafka + producer (L08-02) пишет в `orders.events` с `ts` (epoch millis) в JSON.

```bash
python templates/windowed_agg.py
```

Что увидишь:
- Каждые 20 сек новый batch.
- Сначала пустой output (append: ждём пока окно finalize).
- После 5–15 минут производства появляются финализированные windows.

## Late event experiment

Отправь сообщение с `ts` старее watermark (например 1 час назад):

```bash
docker exec retail360-kafka kafka-console-producer.sh \
    --bootstrap-server localhost:9092 --topic orders.events
> {"order_id":"late1","user_id":"u01","country":"US","amount":99,"ts": <epoch_ms_1h_ago>}
```

В метриках Spark UI → Streaming → "Aggregated Number of Late Records" увеличится. Само событие не попадёт в output.

## Acceptance

- [ ] Windowed output появляется после ~10 min watermark задержки.
- [ ] Late event с очень старым `ts` дроппится (видно в Spark UI).
- [ ] Понимаешь, почему append output mode задерживает emit окна.
- [ ] Понимаешь, что watermark = max(event_ts) - 10 min, а не текущее время.
