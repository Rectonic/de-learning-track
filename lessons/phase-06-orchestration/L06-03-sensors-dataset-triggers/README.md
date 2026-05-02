---
lesson_code: L06-03
phase: 6
order: 3
title: Sensors и dataset triggers
duration_hours: 1.5
prerequisites: [L06-01]
project: P4
artifacts: [file_sensor.py, dataset_chain.py]
tags: [airflow, sensors, datasets, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Не каждый pipeline прибит к расписанию. Часть задач должна стартовать **когда что-то готово**: файл появился в S3, upstream-таблица обновилась, partner закончил выгрузку. Sensors и Datasets превращают Airflow из cron'а в event-driven оркестратор.

## Outcomes

После урока ты можешь:
1. Использовать `S3KeySensor` / `FileSensor` для ожидания внешнего события.
2. Различать `poke` vs `reschedule` mode и правильно выбирать (избегать worker-starvation).
3. Создавать `Dataset` и триггерить downstream DAG'и через `schedule=[Dataset(...)]`.
4. Понимать, что Datasets ≠ Sensors: первое декларативно, второе — активный поллинг.
5. Не страдать от "scheduler full" из-за плохого использования sensors.

## Prerequisites

- [[L06-01-airflow-astro-first-dag|L06-01]] — DAG базовая модель.
- [[L06-02-taskflow-api|L06-02]] — TaskFlow.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 6.
- `02_PROJECT_CATALOG.md` → P4.

## Концепт

> [!abstract] Mental model
> **Sensor** = task, который зацикленно проверяет условие до timeout'а. Activeый поллинг.
> **Dataset** = именованный артефакт. Когда DAG помечает Dataset как `outlets`, downstream DAG'и c `schedule=[Dataset(...)]` триггерятся автоматически. Декларативная связь.

### Sensors — режимы

| Режим | Что делает | Когда |
|---|---|---|
| `poke` (default) | Держит worker slot, проверяет каждые `poke_interval` секунд | Очень короткие ожидания (<5 минут), мало sensors |
| `reschedule` | Освобождает slot между проверками, перепланируется | Долгие ожидания (часы), много sensors одновременно |
| `deferrable=True` (triggerer) | Передаёт условие в triggerer, не ест worker | **Default для production**, async waits |

```python
# плохо: poke на 6 часов с 200 sensors → worker pool помрёт
S3KeySensor(task_id="wait_file", bucket_key="...", mode="poke", timeout=21600)

# хорошо: deferrable, async через triggerer
S3KeySensor(task_id="wait_file", bucket_key="...", deferrable=True, timeout=21600)
```

### Datasets — Airflow 2.4+ паттерн

```python
# Producer DAG
ORDERS_DATASET = Dataset("s3://retail360/bronze/orders/")

@dag(schedule="0 1 * * *", ...)
def producer_dag():
    update = BashOperator(task_id="update_orders",
                          bash_command="retail360 ingest orders --date {{ ds }}",
                          outlets=[ORDERS_DATASET])

# Consumer DAG — триггерится автоматически после producer
@dag(schedule=[ORDERS_DATASET], ...)
def consumer_dag():
    ...
```

Эффект:
- Никаких ExternalTaskSensor / TriggerDagRun — связь декларативная.
- Airflow UI рендерит "Datasets" вкладку — видно граф пайплайнов.
- Один Dataset может триггерить N downstream DAG'ов, и downstream может ждать комбинации (`[D1, D2]` → AND).

### Когда что выбрать

| Что ждём | Решение |
|---|---|
| Файл/key в S3 от внешней системы | `S3KeySensor(deferrable=True)` |
| Завершение задачи в другом DAG'е (внутри Airflow) | `Dataset` (новый путь) или `ExternalTaskSensor` (старый) |
| Условие в БД ("есть ли строки за сегодня?") | `SqlSensor(deferrable=True)` |
| Завершение задачи в той же DAG | `>>` оператор, не sensor |

## Шаги

1. Скопируй `templates/file_sensor.py` и `templates/dataset_chain.py` в `dags/`.
2. `astro dev start`.
3. Triggerи `producer_dag` руками. После завершения проверь Datasets вкладку в UI.
4. `consumer_dag` запустится автоматически — посмотри его DagRun.
5. Сломай: добавь второй consumer на тот же Dataset → оба должны триггериться.
6. Открой `file_sensor.py` → `touch /tmp/expected_file.txt` → DAG разблокируется.

## Interactive scenario

> [!warning] Ситуация
> 50 DAG'ов используют `S3KeySensor(mode="poke", timeout=14400)` для ожидания S3-файлов. Worker pool = 32 слота. Утром в 03:00 все 50 sensors поллят одновременно → новые DAG-runs не стартуют.

> [!success]- Разбор
> Worker starvation. Каждый poke-sensor держит slot. 50 > 32 → очередь на стартующие DAG'и. Решение: переключить на `deferrable=True` (sensors не едят workers, ожидание идёт в triggerer'е). Альтернатива (2.4+): заменить на Datasets, если файл — артефакт другого Airflow DAG'а.

> [!warning] Ситуация 2
> Producer DAG записал `outlets=[Dataset(...)]`, но consumer не триггерится.

> [!success]- Разбор
> Проверь: 1) producer task реально SUCCESS (не SKIPPED) — outlets публикуются только при успехе. 2) Consumer DAG **активирован** в UI. 3) Schedule consumer'а = именно `[ORDERS_DATASET]`, не `'@daily'`. 4) Dataset URI идентичен (символ-в-символ). UI вкладка Datasets покажет последние события.

## AI prompts

> [!example] Refactor prompt
> "У меня есть `ExternalTaskSensor`, который ждёт `dag_a.task_b` и `dag_c.task_d`. Перепиши этот pattern на Datasets: producer DAG'и должны публиковать outlets, consumer schedule = list of Datasets. Объясни, какой gotcha с `data_interval` снимется."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
dags/
  file_sensor.py
  dataset_chain.py    # producer + 2 consumers
```

## Exit criteria

- [ ] Default sensor mode для production знаешь — `deferrable=True`.
- [ ] Видел Datasets вкладку в UI и связь между DAG'ами.
- [ ] Можешь объяснить worker starvation на собеседовании.

## Spaced repetition

- D1: повторить sensor modes таблицу.
- D7: переписать один Sensor → Dataset в своём проекте.
- D30: review — все ли sensors deferrable?
