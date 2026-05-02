---
lesson_code: L05-04
phase: 5
order: 4
title: Snapshots и SCD2 в dbt
duration_hours: 2
prerequisites: [L05-01, L01-06]
project: P3
artifacts: [snapshots/customers.sql]
tags: [dbt, snapshots, scd2, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Source убирает старые значения (`customer_tier` поменялся с silver на gold) — без snapshot history теряется. dbt snapshots = SCD type 2 из коробки: `valid_from`, `valid_to`, `is_current`. Каждый `dbt snapshot` run сравнивает source vs snapshot table.

## Outcomes
- Создаёшь snapshot for `customers` через `check` strategy.
- Применяешь `timestamp` strategy если есть `updated_at`.
- Запрашиваешь as-of-date через `dbt_valid_from/to`.

## Prerequisites
- [[L05-01-dbt-init-sources-staging|L05-01]].
- [[L01-06-scd2-by-hand|L01-06]].

## Концепт

> [!abstract] Mental model
> Snapshot = SCD2 table. dbt каждый run сравнивает source rows с snapshot, expires changed rows (set `dbt_valid_to=now()`) и inserts новые current rows. Auto-managed.

### Strategy `timestamp`

Лучше когда source имеет reliable `updated_at`:

```sql
{% snapshot customers_snapshot %}
{{
    config(
      target_schema='snapshots',
      unique_key='customer_id',
      strategy='timestamp',
      updated_at='updated_at',
    )
}}
select * from {{ source('retail', 'customers') }}
{% endsnapshot %}
```

### Strategy `check`

Когда нет `updated_at`:

```sql
{% snapshot customers_snapshot %}
{{
    config(
      target_schema='snapshots',
      unique_key='customer_id',
      strategy='check',
      check_cols=['email', 'country_code', 'customer_tier'],
    )
}}
select * from {{ source('retail', 'customers') }}
{% endsnapshot %}
```

### dbt-managed columns

| Column | Meaning |
|---|---|
| `dbt_scd_id` | hash unique для row version |
| `dbt_updated_at` | updated_at value at snapshot time |
| `dbt_valid_from` | when row started being valid |
| `dbt_valid_to` | when row stopped being valid (NULL = current) |

### Query as-of

```sql
-- current state
select * from snapshots.customers_snapshot where dbt_valid_to is null;

-- as of 2026-03-15
select * from snapshots.customers_snapshot
where dbt_valid_from <= '2026-03-15'
  and (dbt_valid_to is null or dbt_valid_to > '2026-03-15');
```

### Когда snapshot vs incremental

| | Snapshot | Incremental |
|---|---|---|
| Цель | history of mutable source | append-only fact |
| Run command | `dbt snapshot` | `dbt run` |
| Schema | adds dbt_valid_*/scd_id | as-is + dbt_loaded_at |
| Use case | dim_customer changes over time | fct_orders accumulating |

## Шаги
1. Скопируй snapshot file → `snapshots/customers_snapshot.sql`.
2. `dbt snapshot` — first build (all rows current).
3. UPDATE customer email в bronze.
4. `dbt snapshot` — увидишь expired old + new current row.

> [!warning] Сценарий
> Snapshot strategy `timestamp` с `updated_at='ingested_at'`. Source ingests один раз в час, но row не меняется — каждый snapshot run создаёт новую version.

> [!success]- Разбор
> `updated_at` должно отражать BUSINESS update, не ingestion time. Использовать `customer.updated_at` (when CRM modified). Если такого нет — strategy `check` с `check_cols`.

## AI prompts

> [!example] Senior review
> «Расскажи как реализовать point-in-time join `fct_orders` × snapshot `dim_customers` чтобы revenue был attributed правильному customer tier на момент order_date.»

## Quiz
[[L05-04-snapshots-and-scd2/quiz|Quiz]]

## Anki
[[L05-04-snapshots-and-scd2/anki.csv|anki.csv]]

## External repos
[[L05-04-snapshots-and-scd2/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `snapshots/customers_snapshot.sql`.

## Exit criteria
- [ ] Snapshot работает на customers.
- [ ] Mutation в source отражается expired + new row.
- [ ] As-of-date query возвращает correct historical state.

## Spaced repetition
- D7: разница между timestamp и check strategies.
- D30: dbt-managed columns в snapshot table.
