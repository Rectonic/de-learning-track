---
lesson_code: L06-06
phase: 6
order: 6
title: Cosmos — dbt в Airflow по моделям
duration_hours: 2
prerequisites: [L06-01, L05-09]
project: P4
artifacts: [cosmos_dbt_dag.py]
tags: [airflow, cosmos, dbt, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> "Запустить `dbt run` через `BashOperator`" — anti-pattern. Один task = весь dbt → нет видимости моделей в Airflow UI, нет per-model retry, нет lineage. Cosmos (Astronomer) парсит твой `manifest.json` и превращает каждую dbt модель в отдельный Airflow task. Это и есть production-ready dbt-in-orchestration.

## Outcomes

После урока ты можешь:
1. Установить и сконфигурировать `astronomer-cosmos`.
2. Использовать `DbtTaskGroup` для рендеринга dbt проекта в Airflow tasks.
3. Сравнивать `LoadMode.DBT_MANIFEST` vs `LoadMode.DBT_LS` и выбирать по контексту.
4. Привязывать profile через `ProfileConfig` (Airflow connection).
5. Использовать selectors (`tags`, `select`, `exclude`) внутри Cosmos.

## Prerequisites

- [[L06-01-airflow-astro-first-dag|L06-01]] — Astro CLI.
- [[L05-09-dbt-ci-slim|L05-09]] — slim CI и manifest.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 6.
- `02_PROJECT_CATALOG.md` → P4.

## Концепт

> [!abstract] Mental model
> Cosmos = парсер `manifest.json` + Airflow task generator. Каждая модель = `DbtRunOperator` task. Каждый тест = `DbtTestOperator` task. Зависимости из `ref()` → Airflow `>>`. UI отрисует целый dbt граф.

### Cosmos vs альтернативы

| Решение | Что делает | Плюсы | Минусы |
|---|---|---|---|
| `BashOperator: dbt run` | один task всё | простота | нет видимости, нет per-model retry |
| `BashOperator: dbt run --select X` × N | руками сплитим | per-model контроль | нужно вручную задавать deps |
| **Cosmos `DbtTaskGroup`** | парсит manifest, рендерит граф | автоматический lineage в UI | новая зависимость + setup |
| dbt Cloud Job + API trigger | внешний оркестратор dbt | managed | платно, lock-in |

Cosmos = sweet spot для self-hosted Airflow + dbt-core.

### Load modes

| Mode | Когда |
|---|---|
| `LoadMode.DBT_MANIFEST` | Используешь существующий `manifest.json` (например, из CI artifact). Быстро, не зовёт dbt при парсинге DAG'а. **Default для prod.** |
| `LoadMode.DBT_LS` | Cosmos зовёт `dbt ls` при парсинге → манифест обновляется автоматически. Дольше, но всегда свежий. Хорошо для dev. |
| `LoadMode.AUTOMATIC` | пытается manifest, fallback на ls. |

### ProfileConfig

```python
from cosmos import ProfileConfig
from cosmos.profiles import PostgresUserPasswordProfileMapping

profile_config = ProfileConfig(
    profile_name="retail360",
    target_name="dev",
    profile_mapping=PostgresUserPasswordProfileMapping(
        conn_id="postgres_warehouse",
        profile_args={"schema": "analytics"},
    ),
)
```

Airflow Connection `postgres_warehouse` (UI → Admin → Connections) → Cosmos автогенерирует `profiles.yml` под капотом. **Никаких локальных profiles.yml** в продакшене.

## Шаги

1. В `requirements.txt` добавь `astronomer-cosmos>=1.5.0`.
2. Скопируй `templates/cosmos_dbt_dag.py` в `dags/`.
3. Положи свой dbt project (из L05-01) в `dags/dbt/retail360/`.
4. В Airflow UI → Admin → Connections → создай `postgres_warehouse` (или `duckdb_warehouse`).
5. `astro dev restart`.
6. UI → DAG `cosmos_dbt_marts` → Graph → видишь модели как отдельные tasks!
7. Trigger → выполняется как обычный dbt run, но с per-model логами.

## Interactive scenario

> [!warning] Ситуация
> Cosmos DAG падает на парсинге с `FileNotFoundError: manifest.json not found`. Ты ожидал, что Cosmos сам его создаст.

> [!success]- Разбор
> `LoadMode.DBT_MANIFEST` НЕ генерирует manifest, а только читает существующий. Если его нет → fail. Решения: 1) скомпилируй один раз вручную (`dbt compile`) и закоммить manifest. 2) Используй `LoadMode.DBT_LS` (медленнее DAG parsing, но автогенерирует). 3) Production: один dbt-build job в CI заливает свежий `manifest.json` как artifact, Cosmos его берёт.

> [!warning] Ситуация 2
> 200 моделей в проекте → DAG parsing занимает 30 секунд → scheduler жалуется на slow DAG processing.

> [!success]- Разбор
> Cosmos в `LoadMode.DBT_LS` зовёт dbt при каждом парсинге → медленно. Переключись на `LoadMode.DBT_MANIFEST` со свежим manifest из CI. Также: `render_config=RenderConfig(emit_datasets=False)` уменьшает overhead.

## AI prompts

> [!example] Setup prompt
> "Я хочу заменить мой `BashOperator: dbt run` на Cosmos `DbtTaskGroup`. dbt project в `dags/dbt/retail360/`, target = DuckDB локально. Профиль = Airflow connection `duckdb_warehouse`. Сгенерируй полный DAG-файл с ProfileConfig, RenderConfig (LoadMode.DBT_LS для dev), select=`tag:core`. Объясни каждое решение."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
dags/
  cosmos_dbt_dag.py
  dbt/
    retail360/         # копия dbt проекта
```

## Exit criteria

- [ ] Cosmos рендерит dbt граф в Airflow UI per-model.
- [ ] Profile через Airflow Connection, не локальный profiles.yml.
- [ ] Понимаешь LoadMode trade-offs.
- [ ] Можешь selectors (tag/select/exclude) применить.

## Spaced repetition

- D1: посмотреть на свой Cosmos DAG ещё раз, разобрать generated tasks.
- D7: добавить retry policy per-model через Cosmos.
- D30: связать Cosmos DAG с Datasets (L06-03) — auto-trigger BI refresh.
