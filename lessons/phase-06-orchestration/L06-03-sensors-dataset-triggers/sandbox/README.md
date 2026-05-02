# Sandbox — L06-03

```bash
cp templates/file_sensor.py templates/dataset_chain.py orchestration/dags/
astro dev start
```

## Эксперимент 1: FileSensor

1. UI → `file_sensor_demo` → trigger.
2. Sensor пока ждёт.
3. В соседнем терминале: `astro dev bash` → `touch /tmp/expected_file.txt`.
4. Sensor разблокировался; `process` task ran.

## Эксперимент 2: Dataset chain

1. Trigger `producer_orders` руками.
2. Сразу после SUCCESS — оба consumer DAG'а триггерятся автоматически (UI Datasets вкладка покажет событие).
3. Проверь Graph каждого consumer'а — это нормальный run, не "scheduled".

## Acceptance

- [ ] FileSensor разблокировался по `touch`.
- [ ] Producer → 2 consumers — триггерятся одним событием.
- [ ] Видишь Datasets вкладку с зарегистрированным ORDERS_DATASET.
