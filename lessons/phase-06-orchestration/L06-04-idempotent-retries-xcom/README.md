---
lesson_code: L06-04
phase: 6
order: 4
title: Idempotent retries и XCom правильно
duration_hours: 2
prerequisites: [L06-02, L02-02]
project: P4
artifacts: [idempotent_task.py, idempotent_writer.py]
tags: [airflow, idempotency, retries, xcom, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> 95% production-инцидентов в orchestration — не "code bug", а **retry, который удвоил данные** или **retry, который не повторился потому что прошлый шаг оставил мусор**. Идемпотентность task'а = "повторный запуск с теми же входами оставит систему в том же состоянии". Это **главное свойство production-DAG'а**, важнее любого синтаксиса.

## Outcomes

После урока ты можешь:
1. Писать task, который безопасно перезапускается (идемпотентный по `data_interval_start`).
2. Применять паттерн "delete window + insert" вместо append для overwrite-семантики.
3. Использовать XCom для метаданных, но **не** для передачи данных.
4. Настраивать `retries`, `retry_delay`, `retry_exponential_backoff` под класс задачи.
5. Различать transient errors (retry помогает) vs deterministic errors (retry не поможет, fail fast).

## Prerequisites

- [[L06-02-taskflow-api|L06-02]] — TaskFlow и XCom.
- [[L02-02-idempotency-and-manifest|L02-02]] — идемпотентность на уровне Python.
- [[L04-06-backfill-window-idempotent-overwrite|L04-06]] — overwrite паттерны на storage.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 6.
- `02_PROJECT_CATALOG.md` → P4.

## Концепт

> [!abstract] Mental model
> Каждый task получает **окно** (`data_interval_start`/`end`). Идемпотентный task: 1) удаляет всё, что было записано в этом окне (idempotent delete); 2) пишет новые данные (idempotent insert). Двойной запуск даст тот же результат.

### Анти-паттерны

```python
# ❌ append — retry удвоит rows
@task
def load_orders(ds: str):
    rows = api.fetch(ds)
    db.insert("orders", rows)

# ❌ truncate без окна — retry стирает другие дни
@task
def load_orders(ds: str):
    db.execute("TRUNCATE orders")
    db.insert("orders", api.fetch(ds))

# ✅ delete window + insert
@task
def load_orders(ds: str):
    rows = api.fetch(ds)
    db.execute("DELETE FROM orders WHERE order_date = %s", [ds])
    db.insert("orders", rows)

# ✅ atomic overwrite (Parquet partition)
@task
def write_partition(ds: str):
    rows = api.fetch(ds)
    pq.write_to_dataset(rows, root, partition_cols=["order_date"],
                        existing_data_behavior="delete_matching")
```

### Retry policy — таблица решений

| Класс ошибки | Пример | Retry? | Параметры |
|---|---|---|---|
| Transient: network/timeouts | API 503, S3 connection reset | да | `retries=3, retry_exponential_backoff=True, max_retry_delay=10min` |
| Rate limit | API 429 | да, но с большим delay | `retry_delay=60s+`, jitter |
| Auth/permissions | 401, 403 | нет, fail fast | `retries=0` |
| Schema mismatch | KeyError, type error | нет | `retries=0` |
| Bug в коде | AssertionError, ValueError | нет | `retries=0` |
| OOM | killed by oom-killer | maybe (другой size?) | `retries=1` + alert |

Default DAG-level: `retries=2, retry_delay=5min` — разумный baseline. Override per-task для специальных случаев.

### XCom — границы

В TaskFlow можно вернуть значение и оно станет XCom. Что класть туда:

- ✅ Идентификаторы: `s3://path/file.parquet`, `run_id`, `manifest_path`.
- ✅ Счётчики: `rows_processed=42000`.
- ✅ Status flags: `had_late_data=True`.
- ❌ DataFrames, lists с тысячами элементов, JSON > 10KB.

Если нужно передать массив — **сохраняй в storage, передавай путь**. XCom — это для **управляющих сигналов**, не для данных.

### Backfill-safe rules

1. Task получает окно из контекста (`data_interval_start/end`), не "сегодня".
2. Все side-effects (записи) — scoped по окну.
3. `max_active_runs=1` если task пишет в shared storage без partition isolation.
4. Тесты: запусти task дважды — убедись, что результат идентичен.

## Шаги

1. Скопируй `templates/idempotent_task.py` в `dags/`.
2. Запусти DAG руками за `2026-04-28`.
3. Запусти тот же DAG ещё раз (Clear → re-run) → row count должен быть тот же, не двойной.
4. Симулируй transient fail: добавь `if random() < 0.3: raise ConnectionError`. Запусти 5 раз. Задача обязана пройти за <3 retry.
5. Симулируй deterministic fail: `raise KeyError`. Убедись, что retry **не помогает** — после первой попытки fail (поменяй `retries=0` для этой task).

## Interactive scenario

> [!warning] Ситуация
> Production: `load_orders` упал в 03:15. Retry в 03:20 прошёл успешно. Анализ revenue показывает удвоение rows за этот день.

> [!success]- Разбор
> Не идемпотентный insert. Первая попытка успела записать половину батча, упала. Retry записал весь батч заново → дубли. Fix: либо `DELETE WHERE order_date = ds` перед insert, либо переход на `merge`/`upsert` по `order_id`. Защита: dbt test `unique` на `order_id` поймал бы это в downstream.

> [!warning] Ситуация 2
> `retries=5` на task'е, который зовёт API с истёкшим API key. Каждый retry — новый алерт, oncall выгорел.

> [!success]- Разбор
> 401 — deterministic error. Retry не поможет. Класс ошибок "auth/config" → `retries=0`. Лучше: catch HTTPError 4xx внутри task, сделай `raise AirflowFailException` (не retry'ится) vs `raise AirflowException` (retry'ится).

## AI prompts

> [!example] Idempotency review
> "Вот мой task: `[paste]`. Проверь идемпотентность: запуск дважды с тем же `ds` оставит систему в том же состоянии? Найди все side-effects, которые НЕ scoped окном. Предложи fix без переписывания всего."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 7 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
dags/
  idempotent_task.py        # пример delete-window + insert
include/
  idempotent_writer.py      # библиотечная функция для всех DAG'ов
```

## Exit criteria

- [ ] Можешь объяснить разницу между `AirflowException` и `AirflowFailException`.
- [ ] Каждый твой task scoped окном `data_interval_start`/`end`.
- [ ] Двойной запуск task'а — не удваивает данные.
- [ ] Retry policy выбираешь по классу ошибки.

## Spaced repetition

- D1: проверить idempotency своих task'ов.
- D7: добавить unit-test "запусти дважды — ассерт rowcount одинаков".
- D30: review production DAG'ов — есть ли auth-task с `retries>0`?
