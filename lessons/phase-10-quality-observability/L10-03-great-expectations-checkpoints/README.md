---
lesson_code: L10-03
phase: 10
order: 3
title: Great Expectations — checkpoint flow
duration_hours: 2
prerequisites: [L02-06]
project: P5
artifacts: [gx/, suite.json, checkpoint.yml]
tags: [great-expectations, gx, quality, checkpoint, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> dbt-expectations — для transformation layer. **Great Expectations (GX)** — для **ingest layer**: квартируют batch данных ДО того как он попал в DWH. Native интеграция с pandas/Spark/SQL. Этот урок — как добавить GX checkpoint в Phase 02 ingestion pipeline.

## Outcomes

После урока ты можешь:
1. Инициализировать GX project (`great_expectations init`).
2. Создать **expectation suite** для CSV / Parquet batch.
3. Запустить **checkpoint** в pipeline (Python script или Airflow task).
4. Прочитать Data Docs HTML отчёт.
5. Знать, чем GX отличается от dbt-expectations и Soda.

## Prerequisites

- [[L02-06-bad-records-quarantine|L02-06]] — bad records pattern.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 10.
- `02_PROJECT_CATALOG.md` → P2 ingestion + P5 quality.

## Концепт

> [!abstract] Mental model
> GX = Python-first DQ tool. **Suite** = list expectations (правила). **Batch** = конкретные данные (DataFrame, SQL table, файл). **Checkpoint** = «прогон suite на batch + действие на result». Action = save Data Docs, send Slack, raise exception. В отличие от dbt — работает ДО transformation, на raw stage.

### Архитектура GX

```
DataSource ──► Asset ──► Batch ──► Validator ──► Suite (rules)
                                       │
                                       ▼
                                   Checkpoint ──► Actions (Data Docs, Slack)
```

### Init

```bash
pip install great-expectations
cd gx_project/
great_expectations init   # creates great_expectations/ dir
```

### Connect data source

```python
import great_expectations as gx
from great_expectations.data_context import FileDataContext

context = gx.get_context(mode="file")

datasource = context.sources.add_pandas("retail360-batches")
asset = datasource.add_csv_asset("orders", filepath_or_buffer="raw/orders.csv")
batch_request = asset.build_batch_request()
```

### Создаём suite

```python
suite = context.add_or_update_expectation_suite("orders_v1")
validator = context.get_validator(batch_request=batch_request, expectation_suite=suite)

validator.expect_column_values_to_not_be_null("order_id")
validator.expect_column_values_to_be_unique("order_id")
validator.expect_column_values_to_be_between("amount", min_value=0, max_value=100000)
validator.expect_column_values_to_match_regex("email", r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
validator.expect_table_row_count_to_be_between(min_value=100, max_value=10_000_000)

validator.save_expectation_suite(discard_failed_expectations=False)
```

### Checkpoint

```python
checkpoint = context.add_or_update_checkpoint(
    name="orders_daily_validation",
    validations=[
        {"batch_request": batch_request, "expectation_suite_name": "orders_v1"},
    ],
    action_list=[
        {"name": "store_validation_result", "action": {"class_name": "StoreValidationResultAction"}},
        {"name": "update_data_docs", "action": {"class_name": "UpdateDataDocsAction"}},
    ],
)

result = checkpoint.run()
print("Success:", result.success)

if not result.success:
    raise RuntimeError("GX validation failed — see Data Docs")
```

### Pipeline integration (Airflow task)

```python
from airflow.decorators import task

@task
def validate_orders_batch():
    import great_expectations as gx
    context = gx.get_context()
    result = context.run_checkpoint(checkpoint_name="orders_daily_validation")
    if not result.success:
        raise AirflowException("DQ checkpoint failed")
```

DAG: `extract → validate → load → transform`. Если validate fail — НЕ грузим в silver.

### Data Docs

GX генерит HTML отчёт со всеми expectations и passed/failed batch:
- Open: `gx_project/great_expectations/uncommitted/data_docs/local_site/index.html`
- Можно публиковать в S3 (как static site) для team visibility.

```python
context.build_data_docs()
```

### GX vs dbt-expectations vs Soda

| Tool | Стадия pipeline | Язык | Лучше всего для |
|---|---|---|---|
| **dbt-expectations** | После transformation (DWH SQL) | YAML + Jinja SQL | Tier 1/2 модели в dbt |
| **Great Expectations** | До или вместо transformation (Python data) | Python + JSON suite | Ingest layer, Spark/pandas batches |
| **Soda Core** | Любой stage | YAML SodaCL DSL | Lightweight runtime checks |

**Правило:** в retail360 учим GX для ingest L02-* и dbt-expectations для DWH L05-*.

### Failure modes

- Suite файлы коммитятся, **batch data — нет**. Не закоммить случайно raw/ с PII.
- Слишком много expectations → suite неуправляем. Держать ~10–20 на asset.
- Data Docs в S3 без auth → публичный leak schema. Обязательно private bucket + auth.
- `discard_failed_expectations=True` — выкидывает упавшие при save (no!). Не ставь True.

## Шаги

1. `great_expectations init`.
2. Подключи pandas datasource на CSV из L02-* sandbox.
3. Создай suite с 5 expectations.
4. Создай checkpoint с action_list.
5. Запусти checkpoint, открой Data Docs.
6. Замени raw/orders.csv на сломанные данные → checkpoint должен fail.

## Interactive scenario

> [!warning] Ситуация
> На прошлой неделе orders ingestion пропустил batch с 50% NULL `order_id`. Проблема всплыла через 2 дня в Tier 1 dashboard. Где должен был стоять GX checkpoint?

> [!success]- Разбор
> Между **extract** и **load** в DWH/silver. Логика:
> 1. extract task скачивает CSV в landing/.
> 2. **`validate_orders_batch` checkpoint** — `expect_column_values_to_not_be_null('order_id')` + row count.
> 3. Если pass → move to silver.
> 4. Если fail → отправить в quarantine + Slack alert (severity P1).
>
> Без этой защиты bad batch течёт в DWH, dbt tests тоже валятся, но уже после загрузки и трансформации. GX = первая линия обороны.

## AI prompts

> [!example] Suite generator
> "Сгенерируй GX suite для orders.csv (cols: order_id, user_id, country, amount, ts, email). Покрой 6 quality dimensions из L10-01. Выведи Python код для validator.expect_*."

> [!example] GX vs dbt choice
> "У меня есть Iceberg silver table с 50 моделями. Какие проверки делать в GX, какие в dbt-expectations? Аргументируй на 3 примерах: schema drift, completeness, distribution."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
gx_project/great_expectations/
gx_project/expectations/orders_v1.json
gx_project/checkpoints/orders_daily_validation.yml
```

## Exit criteria

- [ ] `great_expectations init` отработал.
- [ ] Suite с 5+ expectations создана.
- [ ] Checkpoint запускается, success=True на хороших данных.
- [ ] При сломанных данных checkpoint fail.
- [ ] Data Docs HTML открывается.
- [ ] Понимаешь, чем GX отличается от dbt-expectations.

## Spaced repetition

- D1: вспомнить 4 артефакта GX (suite, batch, checkpoint, Data Docs).
- D7: добавить второй suite для silver Parquet через Spark connector.
- D30: review suite на актуальность (drift в business rules).
