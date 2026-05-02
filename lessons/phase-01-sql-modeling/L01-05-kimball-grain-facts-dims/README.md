---
lesson_code: L01-05
phase: 1
order: 5
title: Grain, facts, dimensions — Kimball модель
duration_hours: 2.5
prerequisites: [L01-01]
project: P1
artifacts:
  - sql/dim_customer.sql, dim_product.sql, dim_store.sql, dim_date.sql
  - sql/fct_orders.sql — grain: один заказ-линия
  - docs/metric_catalog.md — определения метрик
tags: [kimball, dimensional-modeling, grain, facts, dimensions, retail-360]
status: ready
last_reviewed: 2026-04-27
---

> [!info] Зачем этот урок
> Без явной grain-декларации команда DE/аналитиков встаёт в тупик при первом же конфликте метрик. **Grain — это первое слово в любой fact-таблице**, и забыть его нельзя.

## Outcomes

После урока ты:
1. Декларируешь grain fact-таблицы одной фразой («один заказ-линия в день»).
2. Различаешь fact (события) и dimension (контекст).
3. Строишь star-schema для Retail 360: `fct_orders` + 4 dim'а.
4. Пишешь metric catalog с явными формулами.
5. Понимаешь, почему «один большой OBT (One Big Table)» — не всегда лучше star-schema.

## Концепт

> [!abstract] Mental model
> **Fact** = событие/измерение (что произошло, сколько, когда). **Dimension** = контекст (кто, где, что за продукт). Schema = звезда: fact в центре, dim'ы вокруг через FK.

### Grain

Первое предложение `dbt_project.yml` модели или `schema.yml` теста:

> «Grain of `fct_orders`: one row per order line per day.»

Без этого:
- «Сумма orders.amount» может означать сумму по заказу или по линии.
- Тесты будут писаться слепо.
- Аналитик задвоит данные через JOIN.

### Star schema для Retail 360

```
                 dim_customer
                       |
dim_date — fct_orders — dim_product
                       |
                  dim_store
```

`fct_orders`:
| Колонка | Тип | Источник |
|---|---|---|
| order_id | BIGINT | source |
| order_line_no | INT | source |
| customer_sk | BIGINT | dim_customer |
| product_sk | BIGINT | dim_product |
| store_sk | BIGINT | dim_store |
| date_sk | INT | dim_date |
| qty | INT | source |
| amount_cents | BIGINT | qty × unit_price |
| status | TEXT | source |

`sk` — **surrogate key** (не natural). Зачем — см. L01-06 (SCD2).

### Дин Date — обязателен

```sql
CREATE TABLE dim_date AS
SELECT
    d::date AS date_actual,
    to_char(d, 'YYYYMMDD')::int AS date_sk,
    extract(year FROM d)::int AS year,
    extract(quarter FROM d)::int AS quarter,
    extract(month FROM d)::int AS month,
    extract(week FROM d)::int AS iso_week,
    extract(dow FROM d)::int AS day_of_week,
    extract(dow FROM d) IN (0, 6) AS is_weekend
FROM generate_series('2020-01-01'::date, '2030-12-31'::date, '1 day') AS g(d);
```

Без dim_date невозможны такие отчёты как «продажи по неделям ISO с праздниками-флагами» без переписывания каждый раз.

### Slowly Changing Dimensions

`dim_customer` может меняться: клиент переехал в другую страну. Варианты:
- **Type 1:** перезаписать (потеряли историю).
- **Type 2:** добавить версию с `valid_from / valid_to / is_current`. История сохраняется, fact'ы привязаны к актуальной версии на момент заказа.
- **Type 0/3/4/6:** редко.

Type 2 — стандарт для DE. Подробно в L01-06.

### OBT (One Big Table) — когда лучше star?

**Star лучше когда:**
- Данные часто обновляются (dimension живёт отдельно).
- Метрики переиспользуются разными BI-командами.
- BI-движок (Looker, Tableau) лучше работает с star.

**OBT лучше когда:**
- Read-only OLAP (Snowflake, BigQuery, DuckDB).
- Денормализация — выигрыш на joins.
- Dashboard с фиксированной структурой.

В курсе ты сделаешь star (Phase 5: dbt) и попробуешь OBT (Phase 7: Spark).

## Шаги

1. Прочитай в `templates/grain-cheatsheet.md` форму декларации.
2. Открой `templates/star-schema.sql` — DDL Kimball-модели для Retail 360.
3. Реши `exercises/01-declare-grain.md`.
4. Реши `exercises/02-build-fct-orders.md`.
5. Закоммить.

## Interactive scenario

> [!warning] Сценарий
> CFO: «Маркетинг говорит 1.2M revenue, продажи говорят 1.4M, аналитика говорит 1.05M. Найди причину».

> [!success]- Разбор
> 95% случаев — **разный grain или разные включения**. Например:
> - Маркетинг считает по дате клика → conversion (lag).
> - Продажи — по дате shipped, аналитика — по placed.
> - Один считает с возвратами (gross), другой без (net).
> - Один включает «cancelled» — другой нет.
> Решение — **metric catalog**: для каждой метрики формула, фильтры, grain.

## AI prompts

> [!example] Grain check
> «Вот SQL [...]. Какой grain результирующего select'а? Какие предположения я делаю про данные? Назови 2 риска двойного счёта.»

## Quiz

См. [[quiz|quiz.md]].

## Anki

См. [[anki|anki.csv]].

## External repos

См. [[external-repos|external-repos.md]].

## Project artifact

```
sql/dim_customer.sql, dim_product.sql, dim_store.sql, dim_date.sql
sql/fct_orders.sql
docs/metric_catalog.md
docs/decisions/0004-star-schema.md
```

## Exit criteria

- [ ] Можешь объявить grain любой fact-таблицы за 30 секунд.
- [ ] Знаешь разницу star vs OBT.
- [ ] Написал metric catalog минимум на 5 метрик.

## Spaced repetition

- **D1:** возьми любой dataset (Kaggle), объяви grain.
- **D7:** объясни Kimball-модель кому-то за 90 секунд.
- **D30:** Mock-interview: «спроектируй DWH для e-commerce» — 30 минут.
