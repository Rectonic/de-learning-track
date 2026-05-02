---
lesson_code: L05-01
phase: 5
order: 1
title: dbt init — sources, staging, ref()
duration_hours: 2
prerequisites: [L01-05, L04-08]
project: P3
artifacts: [dbt_project.yml, models/staging/]
tags: [dbt, sources, staging, ref, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> dbt — стандарт analytics engineering. Структура `sources → staging → marts` — единственный sane workflow в DWH. Без `ref()` твои models становятся spaghetti. Этот урок заложит skeleton, на котором будут все следующие.

## Outcomes
- Инициализируешь dbt project с DuckDB profile (на bronze MinIO/local).
- Объявляешь `sources.yml` для bronze tables.
- Пишешь `stg_orders.sql` через `{{ source('retail', 'orders') }}`.
- Используешь `{{ ref('stg_orders') }}` в downstream models.
- Понимаешь зачем `ref()` (DAG-aware) vs hard-coded table names.

## Prerequisites
- [[L01-05-kimball-grain-facts-dims|L01-05]].
- [[L04-08-duckdb-as-local-athena|L04-08]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 5.
- [[02_PROJECT_CATALOG]] P3 dbt warehouse.

## Концепт

> [!abstract] Mental model
> dbt = SQL + Jinja + DAG. Models — `.sql` файлы с одним `SELECT`, dbt оборачивает в `CREATE OR REPLACE`. `ref()` строит граф зависимостей → правильный порядок выполнения. `source()` отделяет «raw input» от «derived».

### Project layout

```
retail360_dbt/
  dbt_project.yml
  profiles.yml          # обычно ~/.dbt/profiles.yml
  models/
    staging/
      _sources.yml
      stg_orders.sql
      stg_customers.sql
    marts/
      core/
        fct_orders.sql
        dim_customers.sql
  seeds/
  snapshots/
  macros/
  tests/
```

### dbt_project.yml minimal

```yaml
name: retail360
version: 1.0.0
profile: retail360

model-paths: ["models"]
seed-paths: ["seeds"]
test-paths: ["tests"]
macro-paths: ["macros"]
snapshot-paths: ["snapshots"]

models:
  retail360:
    staging:
      +materialized: view
      +schema: staging
    marts:
      +materialized: table
      +schema: marts
```

### profiles.yml (DuckDB)

```yaml
retail360:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: ./retail360.duckdb
      schema: dev
      threads: 4
```

### sources.yml

```yaml
version: 2
sources:
  - name: retail
    schema: bronze
    tables:
      - name: orders
        description: "Raw orders from Stripe"
      - name: customers
```

### stg_orders.sql

```sql
{{ config(materialized='view') }}

with raw as (
    select * from {{ source('retail', 'orders') }}
),
renamed as (
    select
        order_id,
        customer_id,
        order_date,
        amount_cents / 100.0 as amount_usd,
        status,
        ordered_at,
        paid_at
    from raw
)
select * from renamed
```

### Зачем `ref()` vs hard-coded

| | `ref('stg_orders')` | `dev.staging.stg_orders` |
|---|---|---|
| DAG aware | yes | no |
| Auto-create dependency | yes | no |
| Schema portable (dev/prod) | yes | no |
| `dbt run --select +fct_orders` works | yes | no |

## Шаги
1. `make up` поднимает DuckDB.
2. `dbt deps && dbt seed && dbt run` — модели создаются.
3. `dbt docs generate && dbt docs serve` — DAG visualization.
4. Изучи `target/manifest.json` (как dbt видит твой проект).

> [!warning] Сценарий
> Junior пишет `select * from dev.staging.stg_orders` в `fct_orders.sql`. Что объясняешь?

> [!success]- Разбор
> Hard-coded → нет dependency, dbt не знает, что fct_orders зависит от stg_orders. Run order может быть wrong (fct_orders before stg_orders) → fail. Решение: всегда `{{ ref('stg_orders') }}`.

## AI prompts

> [!example] Senior review
> «Покажи мне DAG `dbt ls --select +fct_orders --output json` и объясни какие staging models являются upstream.»

## Quiz
[[L05-01-dbt-init-sources-staging/quiz|Quiz]]

## Anki
[[L05-01-dbt-init-sources-staging/anki.csv|anki.csv]]

## External repos
[[L05-01-dbt-init-sources-staging/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `dbt/retail360/` project с stg_orders, stg_customers, fct_orders draft.

## Exit criteria
- [ ] `dbt run` зелёный.
- [ ] `dbt docs serve` показывает DAG.
- [ ] Все references через `ref()` / `source()`.
- [ ] `_sources.yml` декларирует bronze tables.

## Spaced repetition
- D7: что делает `ref()` vs `source()`.
- D30: layout naming convention staging/marts.
