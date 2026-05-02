---
lesson_code: L01-03
phase: 1
order: 3
title: Window — lag, lead, running totals, frames
duration_hours: 2
prerequisites: [L01-02]
project: P1
artifacts:
  - sql/cohort-retention.sql
  - sql/running-revenue.sql
  - паттерн «разница с предыдущим месяцем»
tags: [sql, window-functions, lag, lead, frames, retention]
status: ready
last_reviewed: 2026-04-27
---

> [!info] Зачем этот урок
> Месяц-к-месяцу рост, retention-кривая, running revenue, «дни между заказами клиента» — все эти аналитические метрики строятся на `lag()`, `lead()` и frame-clauses. Это второй и более глубокий слой window functions.

## Outcomes

После урока ты:
1. Используешь `lag()`, `lead()` для сравнения текущей строки с предыдущей/следующей.
2. Пишешь running total/avg через `OVER (... ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`.
3. Понимаешь разницу `ROWS` vs `RANGE` frame-clause.
4. Строишь retention-кривую по cohort через lag по дате заказа.
5. Считаешь «дни между заказами» одного клиента (gap analysis).

## Prerequisites

- [[L01-02-window-functions-ranking]].

## Концепт

> [!abstract] Mental model
> `lag/lead` — это «соседняя строка в моём partition'е, через ORDER BY». Frame — это **окно строк**, по которому считается агрегат.

### lag и lead

```sql
SELECT
    customer_id,
    order_ts,
    amount_cents,
    lag(amount_cents)  OVER (PARTITION BY customer_id ORDER BY order_ts) AS prev_amount,
    lead(amount_cents) OVER (PARTITION BY customer_id ORDER BY order_ts) AS next_amount,
    order_ts - lag(order_ts) OVER (PARTITION BY customer_id ORDER BY order_ts) AS gap_since_prev
FROM orders;
```

Первая строка в группе → `lag` возвращает `NULL`. Можно дать default: `lag(amount_cents, 1, 0)`.

### Running totals

```sql
SELECT
    order_date,
    daily_revenue,
    sum(daily_revenue) OVER (
        ORDER BY order_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total,
    avg(daily_revenue) OVER (
        ORDER BY order_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS rolling_7d_avg
FROM daily_revenue;
```

Frame: `ROWS BETWEEN ... AND ...` — **сколько строк** включить в окно. Без явного frame: для агрегатов с ORDER BY default — `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. Это **другое** поведение для ties.

### ROWS vs RANGE

- `ROWS` — физические строки (1-я, 2-я, 3-я ...).
- `RANGE` — логические значения (все строки с тем же ORDER BY значением, что и текущая).

Пример: 3 строки с одной и той же датой:
- `ROWS BETWEEN 1 PRECEDING AND CURRENT ROW` → 2 строки в окне.
- `RANGE BETWEEN INTERVAL '0 days' PRECEDING AND CURRENT ROW` → все 3 (та же дата).

В большинстве DE-кейсов используется `ROWS`.

### Retention по cohort

```sql
WITH first_order AS (
    SELECT customer_id, min(order_ts)::date AS cohort_day
    FROM orders GROUP BY customer_id
),
order_with_cohort AS (
    SELECT o.customer_id, fo.cohort_day, o.order_ts::date AS order_day,
           (o.order_ts::date - fo.cohort_day) AS days_since_signup
    FROM orders o JOIN first_order fo USING (customer_id)
)
SELECT
    cohort_day,
    days_since_signup,
    count(DISTINCT customer_id) AS retained_users
FROM order_with_cohort
GROUP BY cohort_day, days_since_signup
ORDER BY cohort_day, days_since_signup;
```

Результат — классическая cohort-table.

## Шаги

1. Прогон `templates/01-lag-lead.sql` — увидишь работу lag/lead на orders.
2. Прогон `templates/02-running-totals.sql`.
3. Реши `exercises/01-mom-growth.md` (month-over-month рост).
4. Реши `exercises/02-cohort-retention.md`.
5. Закоммить: `feat(sql): mom growth and cohort retention`.

## Interactive scenario

> [!warning] Сценарий
> Аналитик показывает «running revenue» график, и значения растут даже в воскресенье, когда продаж не было. Что не так?

> [!success]- Разбор
> Running total с `ORDER BY order_date` без `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, default — `RANGE`. Если есть несколько строк с одной датой — они все включаются. Скорее всего, аналитик неправильно агрегировал по дням ИЛИ frame сработал не так, как ожидался. Решение: сделать `daily_revenue` отдельным CTE с GROUP BY date, потом running total `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.

## AI prompts

> [!example] Window vs self-join
> «Я пишу запрос «дни между заказами клиента» через self-join. Перепиши через lag(). Объясни, в чём выигрыш по производительности на 10M строк.»

## Quiz

См. [[quiz|quiz.md]].

## Anki

См. [[anki|anki.csv]].

## External repos

См. [[external-repos|external-repos.md]].

## Project artifact

```
sql/cohort-retention.sql
sql/running-revenue.sql
sql/order-gap-analysis.sql
```

## Exit criteria

- [ ] Объяснишь lag/lead за 30 секунд.
- [ ] Знаешь разницу ROWS vs RANGE.
- [ ] Cohort-retention пишешь без подсматривания.

## Spaced repetition

- **D1:** напиши rolling 7d avg revenue.
- **D7:** retention-кривая на чистом листе.
- **D30:** объясни кому-то «дни между событиями» через lag — без слайдов.
