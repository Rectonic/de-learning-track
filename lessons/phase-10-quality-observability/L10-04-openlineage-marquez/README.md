---
lesson_code: L10-04
phase: 10
order: 4
title: OpenLineage + Marquez локально
duration_hours: 2
prerequisites: [L06-01, L05-09, L10-01]
project: P11
artifacts:
  - sandbox/templates/marquez-compose.yml
  - sandbox/templates/airflow_openlineage.env
  - sandbox/templates/dbt-ol-wrapper.sh
  - sandbox/templates/manual_emit.py
tags: [openlineage, marquez, lineage, observability, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Когда падает дашборд "revenue", вопрос не "где упало?", а "что upstream поломалось и кому ещё мы должны написать?". Lineage — это карта зависимостей **dataset → job → dataset**, которую собирают автоматически из Airflow/dbt/Spark, а не рисуют руками в Confluence. OpenLineage — open standard, Marquez — его reference backend. Запускаем локально, эмитим события из Airflow и dbt, видим граф в UI.

## Outcomes
- Объяснить модель OpenLineage: `Run` (start/complete/fail) + `Job` + `Dataset` + `facets`.
- Поднять Marquez (API + UI + Postgres) одним `docker compose up`.
- Включить OpenLineage в Airflow через `apache-airflow-providers-openlineage` и увидеть DAG в Marquez.
- Запустить dbt с `dbt-ol` обёрткой и увидеть column-level lineage до моделей.
- Эмитить кастомные события из Python, когда нет встроенного интегратора.

## Prerequisites
- [[L06-01-airflow-astro-first-dag]] — Airflow Astro CLI поднят локально.
- [[L05-09-dbt-ci-slim]] — dbt CI работает, есть проект для лineage-сбора.
- [[L10-01-quality-dimensions-severity]] — понимание, зачем lineage в incident response.

## Map к каркасу
- `01_COURSE_MAP.md` → Phase 10 → "Lineage и discovery".
- `02_PROJECT_CATALOG.md` → P11 (Observability platform).
- `03_REINFORCEMENT_SYSTEM.md` → discrimination cards (lineage vs catalog vs metadata).

## Концепт

> [!abstract] OpenLineage data model
> **Run** = одно выполнение Job, имеет `runId` (UUID), `eventType` (START/COMPLETE/FAIL/ABORT) и timestamp.
> **Job** = код/трансформация, имеет `namespace` (e.g., `airflow://prod`) и `name` (e.g., `retail360_daily.transform_orders`).
> **Dataset** = таблица/файл/топик, имеет `namespace` (e.g., `s3://retail360-bronze`) и `name` (e.g., `orders/order_date=2026-04-28`).
> **Facets** = расширения (schema, columnLineage, dataQualityMetrics, sql, sourceCodeLocation, ownership). Их добавляют интеграции — facet ≠ требование стандарта.

### Архитектура

```
Airflow DAG          dbt run                Spark job              Custom Python
    │                  │                       │                        │
    │ AirflowProvider  │ dbt-ol wrapper        │ openlineage-spark      │ openlineage-python
    └─── HTTP POST ────┴───── HTTP POST ───────┴───── HTTP POST ────────┴── HTTP POST
                                          │
                                          ▼
                                    Marquez API
                                    (http://localhost:5000/api/v1/lineage)
                                          │
                                          ▼
                                    Postgres (state)
                                          │
                                          ▼
                                    Marquez UI
                                    (http://localhost:3000)
```

Каждое событие — JSON-payload, Marquez нормализует в граф и хранит историю всех runs.

### Job vs Dataset graph

Marquez строит **bipartite-граф**: jobs (квадраты) → datasets (кружки) → jobs. Дашборд показывает upstream и downstream от выбранной ноды, плюс таймлайн runs (зелёные/красные точки). При инциденте навигация: «упало `mart_revenue` → kто его пишет? → `transform_revenue` job → последний failed run в 03:14 → log link → upstream dataset `silver/orders` → последний run в 03:10 успех → значит проблема в самом `transform_revenue`».

### Lineage vs metadata catalog

Не путать с DataHub/Amundsen/OpenMetadata: те — каталоги с UI для поиска и владения, lineage там вторичен. OpenLineage — это **протокол сбора** lineage. Marquez — простой backend для local dev и middle-size команд. В prod часто: OpenLineage emit → Marquez/DataHub/OpenMetadata receive.

### Когда lineage спасает

| Сценарий | Без lineage | С lineage |
|---|---|---|
| Dashboard упал | Бегаешь по Slack, спрашиваешь "кто пишет orders?" | Открыл граф, увидел upstream job, починил |
| Migration column type | Грепаешь dbt-проект руками, ждёшь "ой а у меня тоже было" | Marquez показывает все downstream models |
| Compliance audit (PII) | Excel-таблица "где живёт email" | Запрос по schema-facet → все datasets с колонкой email |
| Backfill 30 дней | Не знаешь что ещё перезапустить | Граф downstream → список jobs к replay |

## Шаги

### 1. Поднять Marquez
```bash
cd sandbox/
docker compose -f templates/marquez-compose.yml up -d
# Подожди ~30 сек пока Postgres + API + Web стартанут
curl http://localhost:5000/api/v1/namespaces
# Должен вернуть {"namespaces": []}
open http://localhost:3000  # Marquez UI
```

### 2. Включить OpenLineage в Airflow
Добавь в `airflow/.env` (или Astro `Dockerfile`):
```bash
AIRFLOW__OPENLINEAGE__TRANSPORT='{"type": "http", "url": "http://marquez-api:5000", "endpoint": "api/v1/lineage"}'
AIRFLOW__OPENLINEAGE__NAMESPACE=retail360-dev
```

В Astro проекте `requirements.txt`:
```
apache-airflow-providers-openlineage>=1.8.0
```

Перезапусти Airflow → запусти любой DAG → в Marquez UI появится namespace `retail360-dev` с jobs.

### 3. dbt с OpenLineage wrapper

Установи в dbt-проекте:
```bash
pip install openlineage-dbt
export OPENLINEAGE_URL=http://localhost:5000
export OPENLINEAGE_NAMESPACE=retail360-dbt-dev
dbt-ol run --select fct_orders   # обёртка вокруг dbt run
```

Wrapper парсит `target/manifest.json` + `target/run_results.json` после dbt run и эмитит события в Marquez. В UI увидишь column-level lineage между `stg_orders` → `fct_orders`.

### 4. Manual emit из Python (когда нет интеграции)
См. `sandbox/templates/manual_emit.py` — пример для Python-скрипта, который читает CSV и пишет Parquet. Эмитит START + COMPLETE с input/output datasets.

### 5. Расследование "по таймстампу"
В Marquez UI:
- "Jobs" → выбрать job → таб "Runs" → видны все запуски с durations.
- Кликнуть на failed run → JSON payload с error facet.
- Боковая панель показывает upstream/downstream datasets с links.

## Interactive scenario

> [!warning] "Маркетинг видит вчерашние числа в дашборде Looker"
> Время 10:00. Маркетинг говорит: "revenue dashboard за сегодня пустой". Ты открываешь Marquez. У тебя:
> 1. `mart_revenue_daily` last update 2026-04-27 23:14 (вчера).
> 2. Upstream `fct_orders_daily` — last successful run 2026-04-28 04:00 ✅.
> 3. Между ними job `dbt.run.mart_revenue_daily` — last run 2026-04-28 04:30 **FAILED**.
>
> Что делаешь и в каком порядке?

> [!success]- Разбор
> **Triage за 5 минут (без lineage было бы 30+):**
> 1. **Проверить error facet** в failed run: открыть JSON, посмотреть exception. Например: "column `discount_pct` not found in `fct_orders_daily`".
> 2. **Schema-diff**: в Marquez UI на `fct_orders_daily` сравнить schema снимки между runs — кто-то дропнул колонку.
> 3. **Blame в dbt-репо**: ищем PR, который тронул `fct_orders_daily` — нашли вчерашний merge "rename discount_pct to discount_rate".
> 4. **Downstream impact**: смотрим в Marquez все downstream от `fct_orders_daily` — три mart-модели, два из них сейчас тоже сломаны (просто ещё не зашли в инциденты).
> 5. **Fix forward или rollback**: если можно быстро поправить SQL в downstream — делаем PR + manual `dbt run --select state:modified+`. Если автор PR недоступен — `git revert` миграционного PR + срочный rerun.
> 6. **Postmortem**: фиксируем в `postmortems/2026-04-28-revenue-mart.md`. Action item: добавить dbt contract на `fct_orders_daily`, чтобы переименование колонки роняло CI на PR-стадии (см. [[L05-09-dbt-ci-slim]]).
>
> **Меч**: lineage не предотвращает поломку, но сжимает MTTR с часов до минут.

## AI prompts

> [!example] Socratic check
> "Я говорю, что OpenLineage — это `lineage-as-code`. Спроси меня 5 уточняющих, отличающих его от ручного Confluence-документа: кто эмитит, когда эмитит, что в payload, кто хранит, как это переживёт renaming dataset."

> [!example] Senior code review
> "Вот мой `manual_emit.py`. Проверь: правильно ли я передаю `runId` (одно UUID на START+COMPLETE?), идемпотентно ли это при retry, что произойдёт если HTTP 500 от Marquez (упадёт ли мой ETL или просто потеряем lineage event)."

## Quiz
[[quiz]]

## Anki
[[anki]] — deck `DE::Phase10::Lineage`.

## External repos
[[external-repos]]

## Project artifact
В `retail-360-data-platform` появляется:
- `infra/marquez-compose.yml` — local lineage backend.
- `airflow/include/openlineage_config.yaml` или env-переменные.
- `dbt/Makefile` цель `lineage: dbt-ol run --target=dev`.
- `docs/lineage.md` — runbook "как смотреть lineage при инциденте".

## Exit criteria
- [ ] `marquez-compose.yml` стартует API на :5000, UI на :3000.
- [ ] Airflow DAG отправляет события — namespace `retail360-dev` появляется в UI.
- [ ] `dbt-ol run` создаёт job per model + column-lineage между stg → mart.
- [ ] `manual_emit.py` отправляет START+COMPLETE для вне-airflow скрипта.
- [ ] Документирован runbook "что смотреть при alert на dashboard".

## Spaced repetition
- **D1:** перезапусти `manual_emit.py` 3 раза с разными inputs — увидишь runs в UI.
- **D7:** добавь в `manual_emit.py` `dataQualityMetrics` facet (rowCount, nullCount).
- **D30:** соедини OpenLineage с GE — emit `dataQualityAssertions` facet когда чекпоинт fails.
