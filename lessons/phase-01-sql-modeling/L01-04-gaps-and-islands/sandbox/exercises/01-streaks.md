# Exercise 01 — consecutive-days streaks

Задача: для каждого клиента найти его самую длинную серию подряд идущих дней с заказами.

1. CTE: `daily_activity` — `DISTINCT customer_id, order_ts::date AS day`.
2. CTE: `with_anchor` — добавь `day - (row_number() OVER (PARTITION BY customer_id ORDER BY day) || ' days')::interval AS group_anchor`.
3. CTE: `streaks` — GROUP BY customer_id, group_anchor, count(*) AS streak_len.
4. Финал: `customer_id, max(streak_len)`.

## Размышление

- Почему row_number-anchor работает? *Если дни идут подряд, разница «день - row_num дней» одинаковая. Любой пропуск в днях ломает arithmetic, anchor меняется → новая группа.*
