---
lesson_code: L05-05
phase: 5
order: 5
title: Macros в dbt без злоупотреблений
duration_hours: 1.5
prerequisites: [L05-01]
project: P3
artifacts: [macros/cents_to_dollars.sql]
tags: [dbt, macros, jinja, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Macros — Jinja functions для re-use SQL fragments. Хороший macro: `cents_to_dollars(col)`. Bad macro: 200 строк logic в `.sql` файле. Этот урок — про дисциплину когда писать macro vs обычный CTE.

## Outcomes
- Пишешь simple parameterized macro.
- Знаешь когда macro vs обычный CTE/model.
- Используешь dbt-utils macros (e.g., `surrogate_key`, `pivot`).
- Дebug-аешь macros через `dbt compile`.

## Prerequisites
- [[L05-01-dbt-init-sources-staging|L05-01]].

## Концепт

> [!abstract] Mental model
> Macro — Jinja function returning SQL string. Inline в model: `{{ my_macro(arg) }}`. Compile time: macro expands → final SQL → executed. Если macro делает control flow логику — это сигнал, что лучше написать model.

### When to write macro

✅ Yes:
- Identical SQL fragment в 3+ moodels (`cents_to_dollars(col)`).
- Cross-database compatibility (`{{ dbt_utils.dateadd(...) }}`).
- Parameterized generic test (см. L05-06).

❌ No:
- Логика business → model или CTE.
- Конкретная транзакция/optimization — оставь inline.
- 200 lines control flow — это не macro, это fragility.

### Simple macro

```sql
-- macros/cents_to_dollars.sql
{% macro cents_to_dollars(cents_col, precision=2) %}
    cast({{ cents_col }} as numeric) / 100.0
{% endmacro %}
```

Использование:
```sql
select
    order_id,
    {{ cents_to_dollars('amount_cents') }} as amount_usd
from {{ ref('stg_orders') }}
```

### dbt-utils favorites

| Macro | Зачем |
|---|---|
| `dbt_utils.surrogate_key([col1, col2])` | hash compound primary key |
| `dbt_utils.dateadd(datepart, n, date)` | cross-DB date arithmetic |
| `dbt_utils.pivot(...)` | wide table from long |
| `dbt_utils.star(...)` | select all cols except given |
| `dbt_utils.union_relations(...)` | combine N tables with schema diff |

### Debug

```bash
dbt compile --select my_model
cat target/compiled/retail360/models/.../my_model.sql
```

Compiled SQL — exactly что execute против DB.

## Шаги
1. Создай `macros/cents_to_dollars.sql`.
2. Используй в `stg_orders`.
3. `dbt compile && cat target/compiled/...` — увидишь expanded SQL.
4. `dbt deps` → install dbt-utils, попробуй `surrogate_key`.

> [!warning] Сценарий
> Macro `apply_revenue_logic(model)` 150 lines, вызывается из 4 models. Один из models имеет edge case → если внутри macro.

> [!success]- Разбор
> Macro стал mini-model. Refactor: extract logic в base model `int_revenue_calculations`, models делают `select * from {{ ref('int_revenue_calculations') }}`. Macros резервируй для small reusable fragments.

## Quiz
[[L05-05-macros-without-abuse/quiz|Quiz]]

## Anki
[[L05-05-macros-without-abuse/anki.csv|anki.csv]]

## External repos
[[L05-05-macros-without-abuse/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `macros/cents_to_dollars.sql` + dbt-utils integration.

## Exit criteria
- [ ] Хотя бы 1 custom macro, использован в 2+ models.
- [ ] dbt-utils installed via `packages.yml`.
- [ ] Compiled SQL проверен.

## Spaced repetition
- D7: rule of thumb когда писать macro.
- D30: 5 dbt-utils macros и use cases.
