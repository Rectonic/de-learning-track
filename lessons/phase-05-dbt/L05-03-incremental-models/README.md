---
lesson_code: L05-03
phase: 5
order: 3
title: Incremental models в dbt
duration_hours: 2.5
prerequisites: [L05-01, L02-02]
project: P3
artifacts: [fct_events_daily incremental]
tags: [dbt, incremental, idempotency, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Full refresh fact table на 1B rows = 30 min каждый run. Incremental — только новые/changed rows за последние X часов. dbt incremental models — самая высокоимпактная feature после ref().

## Outcomes
- Конвертируешь `fct_orders` в incremental.
- Используешь `is_incremental()` macro для conditional WHERE.
- Понимаешь strategies: `append`, `merge`, `delete+insert`, `insert_overwrite`.
- Запускаешь backfill через `--full-refresh`.

## Prerequisites
- [[L05-01-dbt-init-sources-staging|L05-01]].
- [[L02-02-idempotency-and-manifest|L02-02]].

## Концепт

> [!abstract] Mental model
> Incremental model = «full table при первом run, дельта при последующих». dbt видит target table → строит SELECT с условием «только новые rows». Стратегия определяет как новые rows записываются.

### Структура

```sql
{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge',
    on_schema_change='sync_all_columns'
) }}

select
    order_id,
    customer_id,
    order_date,
    amount_usd,
    status
from {{ ref('stg_orders') }}

{% if is_incremental() %}
    where ordered_at > (select coalesce(max(ordered_at), '1900-01-01') from {{ this }})
{% endif %}
```

### Strategies

| Strategy | Поведение | Adapter support |
|---|---|---|
| `append` | INSERT ... — без проверки duplicates | all |
| `merge` | MERGE upsert by `unique_key` | snowflake/bigquery/duckdb/databricks |
| `delete+insert` | DELETE matching → INSERT | postgres |
| `insert_overwrite` | overwrite by partition (Spark/BigQuery) | spark/bigquery |

### Late-arriving data

Если row пришла за вчерашний день после run — **lookback window**:

```sql
where ordered_at > (
    select dateadd('hour', -3, max(ordered_at)) from {{ this }}
)
```

3-hour lookback — баланс между miss late rows и re-process cost.

### Backfill

```bash
dbt run --select fct_orders --full-refresh
```

Полностью пересоздаёт таблицу. Используй когда: schema change, bug fix в логике.

### `on_schema_change`

- `ignore` (default): новые cols в SELECT не появятся в target.
- `append_new_columns`: добавит, не тронет existing.
- `sync_all_columns`: добавит + drop missing.
- `fail`: error если schema diff.

## Шаги
1. Конвертируй `fct_orders` в incremental.
2. `dbt run --select fct_orders` — full build.
3. Добавь rows в bronze.
4. `dbt run --select fct_orders` — увидишь только новые в logs.
5. `--full-refresh` — снова full build.

> [!warning] Сценарий
> Incremental model с `unique_key='order_id'` и strategy `append`. После 30 дней replays видишь duplicates.

> [!success]- Разбор
> `append` не использует `unique_key`! Strategy `merge` нужен для upsert. Альтернатива: `delete+insert` (Postgres). Документировано в dbt docs — easy миссtake.

## AI prompts

> [!example] Senior review
> «Если у меня late events до 7 дней — какой lookback window выбрать и какой trade-off с merge?»

## Quiz
[[L05-03-incremental-models/quiz|Quiz]]

## Anki
[[L05-03-incremental-models/anki.csv|anki.csv]]

## External repos
[[L05-03-incremental-models/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `models/marts/core/fct_orders.sql` incremental.

## Exit criteria
- [ ] `fct_orders` incremental с merge strategy.
- [ ] `is_incremental()` filter с lookback window.
- [ ] `--full-refresh` работает для bug fix scenarios.
- [ ] `on_schema_change` set explicitly.

## Spaced repetition
- D7: 4 incremental strategies.
- D30: lookback window для late-arriving data.
