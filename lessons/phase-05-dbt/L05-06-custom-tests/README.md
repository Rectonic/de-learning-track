---
lesson_code: L05-06
phase: 5
order: 6
title: Custom singular и generic tests
duration_hours: 2
prerequisites: [L05-02]
project: P3
artifacts: [tests/singular/, tests/generic/]
tags: [dbt, tests, singular, generic, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Built-in 4 tests + dbt-utils ≈ 80% case. Остальное — custom: «refunds total ≤ orders total», «no future order_date». Singular = одноразовый business invariant. Generic = re-usable с params.

## Outcomes
- Пишешь singular test для business rule.
- Пишешь custom generic test (parameterized).
- Используешь `--store-failures` для debug.
- Тесты бьются по severity (`error`/`warn`).

## Prerequisites
- [[L05-02-dbt-tests-docs-freshness|L05-02]].

## Концепт

> [!abstract] Mental model
> Test в dbt = `SELECT ... HAVING violations`. Если 0 rows → pass. Singular: `.sql` file под `tests/`. Generic: macro под `tests/generic/` или `macros/` с prefix `test_`.

### Singular test

```sql
-- tests/refunds_le_orders.sql
select
    order_date,
    sum(case when status = 'refunded' then amount_usd else 0 end) as refunded,
    sum(case when status = 'paid' then amount_usd else 0 end) as paid
from {{ ref('fct_orders') }}
group by order_date
having sum(case when status = 'refunded' then amount_usd else 0 end)
     > sum(case when status = 'paid' then amount_usd else 0 end)
```

Если есть row → fail. Test name = filename (без `.sql`).

### Custom generic test

```sql
-- tests/generic/test_no_future_dates.sql
{% test no_future_dates(model, column_name) %}
    select *
    from {{ model }}
    where {{ column_name }} > current_date
{% endtest %}
```

Use в schema.yml:
```yaml
columns:
  - name: order_date
    tests:
      - no_future_dates
```

### Severity

```yaml
columns:
  - name: status
    tests:
      - accepted_values:
          values: ['paid', 'pending', 'cancelled', 'refunded']
          severity: warn       # default error
          warn_if: ">10"
          error_if: ">100"
```

### Workflow

1. Написать singular для конкретного case.
2. Если повторяется — generalize в generic.
3. Caplog warnings, alert errors в Slack/PagerDuty.

## Шаги
1. Создай `tests/refunds_le_orders.sql`.
2. `dbt test --select fct_orders` — должен пройти.
3. Создай `tests/generic/test_no_future_dates.sql`.
4. Применяй к `order_date`, `paid_at`.
5. Test с `--store-failures` → debug table.

> [!warning] Сценарий
> Custom test возвращает 100K violating rows. Storage растёт.

> [!success]- Разбор
> `severity: warn` + `warn_if: ">100"` + `limit` в test. Для production: alerting не by row count, а by ratio (`> 1% of total`).

## Quiz
[[L05-06-custom-tests/quiz|Quiz]]

## Anki
[[L05-06-custom-tests/anki.csv|anki.csv]]

## External repos
[[L05-06-custom-tests/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `tests/refunds_le_orders.sql` + `tests/generic/no_future_dates.sql`.

## Exit criteria
- [ ] Хотя бы 2 singular tests на business invariants.
- [ ] Хотя бы 1 custom generic test использован 2+ раза.
- [ ] Severity warn vs error explicit на critical tests.

## Spaced repetition
- D7: разница singular vs generic test.
- D30: severity и warn_if/error_if.
