---
lesson_code: L06-07
phase: 6
order: 7
title: Dagster — параллельная сессия (assets)
duration_hours: 2
prerequisites: [L06-01]
project: P4
artifacts: [dagster_project/]
tags: [dagster, assets, orchestration, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Airflow доминирует, но **Dagster — главная альтернатива** в современном DE-стэке. Знать обе полезно для собеседований и архитектурных решений. Главная философская разница: Airflow думает в **tasks** (что запустить), Dagster — в **assets** (какие данные продюсируются). Для аналитика, переходящего в DE, asset-thinking часто *более* интуитивен — это материализованные таблицы и файлы, а не job'ы.

## Outcomes

После урока ты можешь:
1. Запустить локально Dagster через `dagster dev` за 1 команду.
2. Определить asset через `@asset` декоратор и понять, чем он отличается от Airflow task.
3. Прочитать asset-граф в Dagster UI (Asset Catalog).
4. Использовать `@multi_asset` для генерации связанных assets из одной функции.
5. Сравнить asset-driven (Dagster) и task-driven (Airflow) подходы и выбрать осмысленно.

## Prerequisites

- [[L06-01-airflow-astro-first-dag|L06-01]] — для контраста с Airflow.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 6.
- `02_PROJECT_CATALOG.md` → P4.

## Концепт

> [!abstract] Mental model
> **Asset** = именованный артефакт данных (таблица, файл, ML-модель). Зависимости заявляются через типы аргументов: если `silver_orders` берёт `bronze_orders` параметром — Dagster сам строит граф. Lineage не "выводится из tasks", а **является первичной декларацией**.

### Сравнение

```python
# Airflow task-thinking
@task
def load_orders():
    api.fetch().to_parquet("bronze/orders/")

@task
def transform_orders():
    pd.read_parquet("bronze/orders/").to_parquet("silver/orders/")

load_orders() >> transform_orders()
```

```python
# Dagster asset-thinking
@asset
def bronze_orders() -> pd.DataFrame:
    return api.fetch()

@asset
def silver_orders(bronze_orders: pd.DataFrame) -> pd.DataFrame:
    return clean(bronze_orders)
```

В Dagster:
- Параметр `bronze_orders` = upstream dependency (по имени).
- Возвращаемое значение → IO Manager (configurable: parquet/Postgres/S3) автоматически материализует.
- UI показывает **граф данных**, не граф задач.

### Сильные стороны Dagster

- **Asset Catalog** — встроенный каталог датасетов с lineage, metadata, last-materialized.
- **IO managers** — отделение бизнес-логики от storage. `@asset` возвращает DataFrame, manager решает, куда его положить.
- **Software-defined assets (SDA)** — asset-граф это код, можно параметризовать и тестировать.
- **dagster-dbt** интеграция — каждая dbt модель = asset (нативно, без манипуляций с manifest).
- Лучшее тестирование (pytest по asset'у вместо целого DAG'а).

### Сильные стороны Airflow

- **Зрелая экосистема**: 1000+ providers (S3, Snowflake, Databricks, Slack, ...).
- **MWAA / managed services** — широкий выбор.
- Стандарт индустрии — больше людей знают.
- `pendulum` time semantics, `data_interval` — для time-series данных удобнее.

### Когда выбрать что

| Случай | Выбор |
|---|---|
| Существующая команда, time-series data, MWAA | Airflow |
| Greenfield analytics, ML pipelines, asset thinking | Dagster |
| Нужно много providers (Slack, JIRA, S3, Vault) | Airflow |
| Нужен встроенный data catalog + lineage | Dagster |

Для этого курса: **главный — Airflow** (стандарт), Dagster — параллельная сессия для full-stack видимости.

## Шаги

1. `pip install dagster dagster-webserver` (отдельный venv от Astro).
2. Скопируй `templates/retail_assets.py` в свежий folder `dagster_project/`.
3. `cd dagster_project && dagster dev` → UI на http://localhost:3000.
4. UI → Assets → видишь граф `bronze_orders → silver_orders → fct_orders_daily`.
5. Кликни asset → "Materialize" → видишь как Dagster материализует upstream сначала.
6. Открой "Materializations" tab — каждый asset имеет историю и metadata.

## Interactive scenario

> [!warning] Ситуация
> Тебя спросили: "Зачем нам Dagster, если у нас уже Airflow?". Что ответить?

> [!success]- Разбор
> Не "лучше" — **другой угол**. Если работа = ETL pipelines с time-series и широкой интеграцией → Airflow. Если работа = ML/analytics assets с lineage и каталогом → Dagster выигрывает на ergonomics и наблюдаемости. Решение по ROI, не по моде. Многие команды используют оба: Airflow для legacy ETL, Dagster для новой analytics платформы.

> [!warning] Ситуация 2
> `@asset` функция возвращает DataFrame на 10M rows. Где он хранится?

> [!success]- Разбор
> Зависит от `IOManager`. Default — pickle на локальный диск (только для dev). Production: настрой `parquet_io_manager` (S3/MinIO) или `snowflake_io_manager` через `Definitions(resources={"io_manager": ...})`. Никогда не оставляй default IO manager в prod — он "память съест".

## AI prompts

> [!example] Comparison prompt
> "Я знаю Airflow. За 3 минуты объясни Dagster через mental-bridge: что в Airflow называется X, в Dagster — Y. Покрой: DAG, task, scheduler, sensor, XCom, connection. Без воды, табличкой."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
dagster_project/
  pyproject.toml
  retail_assets.py
  workspace.yaml
```

## Exit criteria

- [ ] Можешь объяснить asset vs task разницу за 60 секунд.
- [ ] Запустил Dagster локально, увидел Asset Catalog.
- [ ] Знаешь, что такое IO Manager и почему default — не для prod.
- [ ] Можешь обоснованно выбрать Airflow или Dagster для конкретного use-case.

## Spaced repetition

- D1: повторить comparison таблицу.
- D7: переписать один Airflow `@task` в `@asset` для тренировки.
- D30: review своей карьерной траектории — нужен ли Dagster в списке навыков для целевых ролей?
