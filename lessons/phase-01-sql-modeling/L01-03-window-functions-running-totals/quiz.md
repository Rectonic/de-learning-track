# Quiz — L01-03 lag, lead, running totals

> Confidence до: __ После: __

> [!question] 1. Что возвращает `lag(amount_cents) OVER (PARTITION BY customer_id ORDER BY order_ts)` для первой строки клиента?
> [!success]- Ответ
> NULL — нет предыдущей строки. Можно задать default: `lag(amount_cents, 1, 0)`.

> [!question] 2. Чем `ROWS` frame отличается от `RANGE`?
> [!success]- Ответ
> ROWS — физические N строк (1-я, 2-я ...). RANGE — все строки с тем же ORDER BY значением. Если есть ties по дате, RANGE включит их все, ROWS — только N.

> [!question] 3. Default frame для агрегата с ORDER BY (без явного frame)?
> [!success]- Ответ
> `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. Это **не** ROWS — может удивить, если есть ties.

> [!question] 4. Running total — каноничный синтаксис?
> [!success]- Ответ
> `sum(x) OVER (ORDER BY date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`. Явный ROWS — чтобы избежать сюрпризов RANGE.

> [!question] 5. Rolling 7-day average?
> [!success]- Ответ
> `avg(x) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` — 6 предыдущих + текущая = 7.

> [!question] 6. Как посчитать «дни между текущим и предыдущим заказом клиента»?
> [!success]- Ответ
> `order_ts - lag(order_ts) OVER (PARTITION BY customer_id ORDER BY order_ts)`.

> [!question] 7. Cohort retention — какой первый шаг?
> [!success]- Ответ
> CTE `first_order_per_customer` с `min(order_ts)`. Дальше — JOIN всех заказов с cohort_day, считать `days_since_signup`, агрегировать `count distinct customer_id`.

> [!question] 8. Почему running total без ROWS даёт неожиданный результат для дат с ties?
> [!success]- Ответ
> Default RANGE включает **все** строки с той же датой → не «running», а «уже включая текущий день». Решение: либо ROWS, либо предварительный GROUP BY по дню.

> [!question] 9. Можно ли в одной строке использовать несколько `OVER`?
> [!success]- Ответ
> Да: `SELECT lag(x) OVER (...), avg(x) OVER (...), rank() OVER (...)`. Каждая window независима. Можно использовать `WINDOW w AS (...)` для DRY.

> [!question] 10. Когда window function в Postgres медленнее GROUP BY?
> [!success]- Ответ
> Когда нужен **только агрегат на группу** (без per-row контекста). Window требует sort всей partition + проход; GROUP BY может использовать hash aggregation. Если не нужен per-row — выбирай GROUP BY.
