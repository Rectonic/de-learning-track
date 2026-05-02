---
lesson_code: L10-02
phase: 10
order: 2
title: dbt-expectations advanced
duration_hours: 2
prerequisites: [L05-02, L05-06]
project: P5
artifacts: [tests/, store_failures_macro.sql]
tags: [dbt, dbt-expectations, quality, advanced, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> dbt schema tests из L05-02 (`not_null`, `unique`, `accepted_values`, `relationships`) — base. Для production tier 1 нужны: distribution checks, anomaly detection, regex, multi-column constraints. Пакет **dbt-expectations** даёт 60+ generic tests + paradigm `store_failures` для investigation.

## Outcomes

После урока ты можешь:
1. Установить `dbt-expectations` и использовать 5+ продвинутых tests.
2. Включить `store_failures` для починки тестов on-call.
3. Написать кастомный generic test (singular vs generic).
4. Понимать, что такое test severity (`error`/`warn`) и где config.
5. Связать failing tests с `severity P0–P3` policy.

## Prerequisites

- [[L05-02-dbt-tests-docs-freshness|L05-02]] — base tests + freshness.
- [[L05-06-custom-tests|L05-06]] — singular tests.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 10.
- `02_PROJECT_CATALOG.md` → P5.

## Концепт

> [!abstract] Mental model
> dbt-expectations — это `expect_*` tests как в Great Expectations, но native через dbt. Запускаются как обычные tests (`dbt test`). `store_failures: true` сохраняет failing rows в audit table — критично для on-call: видишь не только «упало», но и «какие именно rows». Severity (error/warn) определяет exit code dbt и поведение CI.

### Установка

`packages.yml`:
```yaml
packages:
  - package: dbt-labs/dbt_utils
    version: [">=1.1.1", "<2.0.0"]
  - package: calogica/dbt_expectations
    version: [">=0.10.0", "<1.0.0"]
```

```bash
dbt deps
```

### Полезные expectations

#### Distribution / numerical
```yaml
- dbt_expectations.expect_column_values_to_be_between:
    column_name: amount
    min_value: 0
    max_value: 10000
    row_condition: "country = 'US'"   # filter rows
    strictly: false
- dbt_expectations.expect_column_mean_to_be_between:
    column_name: amount
    min_value: 50
    max_value: 200
- dbt_expectations.expect_column_stdev_to_be_between:
    column_name: amount
    min_value: 10
    max_value: 500
```

#### Анти-аномалии
```yaml
- dbt_expectations.expect_column_value_lengths_to_be_between:
    column_name: order_id
    min_value: 8
    max_value: 32
- dbt_expectations.expect_column_values_to_match_regex:
    column_name: email
    regex: "^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$"
- dbt_expectations.expect_row_values_to_have_recent_data:
    column_name: loaded_at
    datepart: hour
    interval: 4
```

#### Multi-column
```yaml
- dbt_expectations.expect_compound_columns_to_be_unique:
    column_list: [order_date, order_id]
- dbt_expectations.expect_table_row_count_to_be_between:
    min_value: 100
    max_value: 1000000
```

### Severity

```yaml
- dbt_expectations.expect_row_values_to_have_recent_data:
    column_name: loaded_at
    datepart: hour
    interval: 4
    config:
      severity: warn          # warn vs error (default)
      warn_if: ">10"           # >10 fails → warn
      error_if: ">100"
      store_failures: true     # SAVE failing rows
```

`error` — exit 1, ломает CI. `warn` — exit 0, отчёт.

### `store_failures` — investigation game-changer

После `dbt test`:
- Failing rows сохраняются в `dbt_test__audit.<test_name>` schema.
- Можно SELECT'нуть и посмотреть, **какие именно** rows нарушили expectation.

Без `store_failures` — только сообщение «42 rows failed». С `store_failures` — конкретные `order_id`'ы для root-cause.

```sql
SELECT * FROM dbt_test__audit.dbt_expectations_expect_column_values_to_be_between_fct_orders_amount
LIMIT 100;
```

### Kастомный generic test

`tests/generic/test_positive_amount.sql`:
```sql
{% test positive_amount(model, column_name) %}
    SELECT *
    FROM {{ model }}
    WHERE {{ column_name }} <= 0
{% endtest %}
```

Использование:
```yaml
columns:
  - name: amount
    tests:
      - positive_amount
```

### Singular test (file-based)

`tests/singular/revenue_balance.sql`:
```sql
-- fail if revenue total != sum of order_items
SELECT
    sum(o.amount) AS orders_total,
    sum(i.price * i.quantity) AS items_total
FROM {{ ref('fct_orders') }} o
JOIN {{ ref('fct_order_items') }} i USING (order_id)
HAVING abs(orders_total - items_total) > 0.01
```

Любой returned row = test fail.

### Связка с severity policy (L10-01)

В `meta`:
```yaml
- name: fct_orders
  meta:
    tier: 1
    owner: boris
    severity_on_fail: P1
  tests:
    - dbt_expectations.expect_table_row_count_to_be_between:
        min_value: 100
        config:
          severity: error
```

CI hook: при error → notify Slack channel **Tier 1 alerts** с severity `P1`.

## Шаги

1. Добавь `dbt-expectations` в `packages.yml` + `dbt deps`.
2. Включи 5 advanced tests на `fct_orders`.
3. Включи `store_failures: true` на двух самых критичных.
4. Запусти `dbt test`.
5. Когда test провалится — SELECT из `dbt_test__audit.*` посмотри причину.

## Interactive scenario

> [!warning] Ситуация
> `dbt test` falls on `expect_column_mean_to_be_between(amount, min=50, max=200)`. Mean сегодня 250. Что делаешь?

> [!success]- Разбор
> 1. Посмотри `store_failures` audit table — какие именно rows завышены.
> 2. Возможные причины: 1) bug в fx rate (USD vs EUR), 2) промо событие big-ticket, 3) duplicate orders, 4) data corruption upstream.
> 3. Если promo — расширь threshold (max=400) **с комментарием в schema.yml** про reason.
> 4. Если bug — fix upstream и re-run.
> 5. Никогда **не выключай test** «потому что валится». Это alert работает правильно — проблема в данных.

## AI prompts

> [!example] Test generator
> "Сгенерируй блок dbt-expectations tests для модели `fct_orders` (cols: order_id, user_id, country, amount, ts). Cover все 6 quality dimensions из L10-01."

> [!example] Threshold tuning
> "У меня `expect_column_mean_to_be_between(amount, 50, 200)` валится 1 раз в неделю на promo events. Как сделать tolerance: 1) row_condition exclude promo, 2) шире bounds, 3) anomaly detection? Pros/cons каждого."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
dbt_project/packages.yml
dbt_project/models/marts/fct_orders.yml          # с advanced tests
dbt_project/tests/generic/positive_amount.sql
dbt_project/tests/singular/revenue_balance.sql
```

## Exit criteria

- [ ] `dbt-expectations` установлен.
- [ ] 5+ advanced tests на Tier 1 модели.
- [ ] `store_failures: true` на критичных тестах.
- [ ] Кастомный generic test создан.
- [ ] Понимаешь severity (error vs warn) и connection с L10-01 policy.

## Spaced repetition

- D1: вспомнить 5 expectations (between, mean, regex, recent_data, compound_unique).
- D7: добавить распределение тестов на silver layer.
- D30: review failed tests — есть ли patterns (всегда тот же day-of-week?).
