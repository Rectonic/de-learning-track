---
lesson_code: L05-02
phase: 5
order: 2
title: dbt tests, docs, freshness
duration_hours: 2
prerequisites: [L05-01]
project: P3
artifacts: [schema.yml, docs/]
tags: [dbt, tests, docs, freshness, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Без tests dbt = «SQL запустилось». С tests = data contract: `not_null`, `unique`, `accepted_values`, `relationships`. Plus freshness — alerting когда source stale. Plus docs — single source of truth для бизнеса. Без них trust data = надеяться.

## Outcomes
- Декларируешь generic tests в `schema.yml` (4 встроенных + dbt-utils).
- Запускаешь `dbt test` локально и в CI.
- Конфигуришь `freshness:` для critical sources.
- Генеришь dbt docs с descriptions, lineage.

## Prerequisites
- [[L05-01-dbt-init-sources-staging|L05-01]].

## Концепт

> [!abstract] Mental model
> Tests — assertions: «эта column всегда unique». dbt компилирует их в `SELECT ... HAVING violations`. Если 0 rows → pass. Тесты бывают **generic** (декларация в YAML) и **singular** (свой SQL). Docs — markdown в models/columns descriptions.

### Generic tests (built-in)

```yaml
version: 2
models:
  - name: stg_orders
    description: "One row per order"
    columns:
      - name: order_id
        description: "Unique order identifier"
        tests:
          - not_null
          - unique
      - name: status
        tests:
          - accepted_values:
              values: ['paid', 'pending', 'cancelled', 'refunded']
      - name: customer_id
        tests:
          - relationships:
              to: ref('stg_customers')
              field: customer_id
```

### Source freshness

```yaml
sources:
  - name: retail
    tables:
      - name: orders
        loaded_at_field: ingested_at
        freshness:
          warn_after: {count: 12, period: hour}
          error_after: {count: 24, period: hour}
```

`dbt source freshness` → проверяет max(ingested_at) vs now.

### Doc blocks (re-usable descriptions)

```yaml
{% docs orders_status %}
Order lifecycle status.
- `pending`: created, not paid yet
- `paid`: charge succeeded
- `cancelled`: customer cancelled
- `refunded`: money returned
{% enddocs %}
```

В schema.yml:
```yaml
- name: status
  description: '{{ doc("orders_status") }}'
```

### Workflow
```bash
dbt run        # build models
dbt test       # run tests
dbt source freshness  # check freshness
dbt docs generate && dbt docs serve
```

## Шаги
1. Заполни `_models.yml` для `stg_orders` (4 generic tests).
2. `dbt test` — должны пройти.
3. Намеренно сломай data → один тест должен fail.
4. `dbt source freshness` — проверь warn/error thresholds.
5. `dbt docs serve` → пройдись по lineage.

> [!warning] Сценарий
> dbt test fail: `unique` test на `order_id` нашёл 5 duplicates.

> [!success]- Разбор
> 1. `dbt test --select stg_orders --store-failures` → table `dbt_test__failures.unique_stg_orders_order_id` с violating IDs.
> 2. Lookup в bronze — может быть pagination duplicate.
> 3. Fix в staging dedup pattern (`row_number() over (partition by order_id ...)`)
> 4. Re-test green.

## AI prompts

> [!example] Senior review
> «Перечисли 5 generic tests из dbt-utils и расскажи когда каждый применять.»

## Quiz
[[L05-02-dbt-tests-docs-freshness/quiz|Quiz]]

## Anki
[[L05-02-dbt-tests-docs-freshness/anki.csv|anki.csv]]

## External repos
[[L05-02-dbt-tests-docs-freshness/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `models/staging/_models.yml` с tests, `dbt docs serve` site.

## Exit criteria
- [ ] Каждый stg model имеет not_null + unique на key column.
- [ ] Status enum через accepted_values.
- [ ] Source freshness с warn/error thresholds.
- [ ] dbt docs site работает.

## Spaced repetition
- D7: 4 built-in generic tests.
- D30: разница между warn_after и error_after в freshness.
