---
lesson_code: L06-02
phase: 6
order: 2
title: TaskFlow API и dependencies
duration_hours: 1.5
prerequisites: [L06-01]
project: P4
artifacts: [taskflow_example.py]
tags: [airflow, taskflow, xcom, dependencies, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Старый API Airflow заставляет писать Operators, явные XCom push/pull, тонну boilerplate. TaskFlow API превращает Python-функции в tasks одним декоратором, передаёт значения как обычные аргументы, и автоматически выводит граф зависимостей. Это то, **как пишут DAG'и в 2025+**.

## Outcomes

После урока ты можешь:
1. Превратить чистую Python-функцию в Airflow task через `@task`.
2. Передавать значения между tasks через прямой вызов (`b = task_b(task_a())`) без явного XCom.
3. Использовать `.expand()` для динамического fan-out (parallel processing).
4. Решать, когда оставить classic Operator (Bash, SQL, Sensor) vs `@task`.
5. Понимать, что XCom хранится в metadata DB и почему **не передавать большие объекты**.

## Prerequisites

- [[L06-01-airflow-astro-first-dag|L06-01]] — DAG, scheduler, базовая модель.
- [[L02-01-typing-pathlib-logging|L02-01]] — Python typing.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 6.
- `02_PROJECT_CATALOG.md` → P4.

## Концепт

> [!abstract] Mental model
> TaskFlow API — это синтаксический сахар, который скрывает ручной XCom: возвращаешь значение из `@task` функции — Airflow сам кладёт в XCom; передаёшь как аргумент в следующий `@task` — Airflow сам делает pull. Граф зависимостей выводится из вызовов.

### Сравнение

```python
# Classic API
def fetch_orders(**context):
    data = api.get_orders(context["ds"])
    context["ti"].xcom_push(key="orders", value=data)

def parse_orders(**context):
    raw = context["ti"].xcom_pull(task_ids="fetch_orders", key="orders")
    return parse(raw)

t1 = PythonOperator(task_id="fetch_orders", python_callable=fetch_orders)
t2 = PythonOperator(task_id="parse_orders", python_callable=parse_orders)
t1 >> t2
```

```python
# TaskFlow
@task
def fetch_orders(ds: str) -> list[dict]:
    return api.get_orders(ds)

@task
def parse_orders(orders: list[dict]) -> dict:
    return parse(orders)

parse_orders(fetch_orders("{{ ds }}"))
```

### Dynamic Task Mapping (`.expand()`)

Запускает task N раз параллельно, по одному на элемент списка:

```python
@task
def list_partitions(ds: str) -> list[str]:
    return [f"{ds}/h={h:02d}" for h in range(24)]

@task
def process_partition(partition: str) -> int:
    return process(partition)

process_partition.expand(partition=list_partitions("{{ ds }}"))
```

В UI каждый mapped task = свой "квадрат" с индексом. Удобно для часовых партиций, retry per-shard, и т.д.

### XCom — ловушки

- **Хранится в metadata DB** (по умолчанию). `value` сериализуется в JSON.
- Лимит: ~48KB после JSON. Большие данные → пиши в S3/MinIO, возвращай **путь**, не контент.
- Custom XCom backend (S3) для больших значений — production-pattern, не для обучения.
- TaskFlow возвращаемое значение → автоматически XCom; **не возвращай DataFrame**.

### Когда оставить classic Operator

- BashOperator: вызов CLI или command line tool — естественный fit.
- SQLExecuteQueryOperator, S3KeySensor, других готовых operators — переписывать в `@task` бессмысленно.
- KubernetesPodOperator: запуск тяжёлых jobs в отдельных подах — нужен явный operator.

## Шаги

1. Открой Astro проект из L06-01.
2. Скопируй `templates/taskflow_example.py` в `dags/`.
3. `astro dev start` (если не запущен).
4. Trigger DAG → смотри Graph view: tasks связаны автоматически без `>>`.
5. В Gantt видно как `process_partition` запустился N раз параллельно.
6. Кликни на mapped task → "Mapped Tasks" tab → видно индексы.

## Interactive scenario

> [!warning] Ситуация
> Возвращаешь из `@task` pandas DataFrame на 500K rows. DAG падает с `OperationalError: too long for column type bytea`.

> [!success]- Разбор
> XCom — не для DataFrames. Сохрани parquet в MinIO/S3 в `@task`, верни путь (`s3://bucket/path/file.parquet`). Следующий `@task` читает по пути. Граница: всё, что больше пары килобайт metadata, → в storage, в XCom только идентификатор.

> [!warning] Ситуация 2
> `expand()` на 10000 элементов → DAG processor лагает.

> [!success]- Разбор
> Лимит mapped task instances — `core.max_map_length` (default 1024). Для большего — батчируй через `expand_kwargs` или используй `KubernetesPodOperator` с явными partition keys, или Spark job. UI плохо рендерит >1000 квадратов.

## AI prompts

> [!example] Refactor prompt
> "Вот мой DAG в classic API: `[paste]`. Перепиши в TaskFlow API: преврати PythonOperator'ы в `@task`, убери явные xcom_push/pull, выведи граф зависимостей через вызовы. BashOperator для CLI оставь как есть. Объясни каждое решение."

## Quiz

См. [[quiz]] — 6 вопросов на TaskFlow и XCom ловушки.

## Anki

См. [[anki|anki.csv]] — 6 карточек, deck `DE::Phase06::TaskFlow`.

## External repos

См. [[external-repos]].

## Project artifact

```
dags/
  taskflow_example.py    # 3 @task функции + .expand()
```

## Exit criteria

- [ ] Можешь переписать classic-style DAG в TaskFlow без подсказки.
- [ ] Знаешь лимит XCom и помнишь "только идентификаторы, не данные".
- [ ] Использовал `.expand()` хотя бы раз.

## Spaced repetition

- D1: 5 минут — переписать ещё один classic DAG.
- D7: добавить `.expand()` в свой `retail360_daily`.
- D30: review своего кода на anti-pattern "DataFrame через XCom".
