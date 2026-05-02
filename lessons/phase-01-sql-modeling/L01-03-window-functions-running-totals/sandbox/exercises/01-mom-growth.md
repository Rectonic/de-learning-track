# Exercise 01 — month-over-month growth

1. CTE: `monthly_revenue` — сумма по месяцу.
2. CTE: `with_prev` — добавить `lag(monthly_rev) OVER (ORDER BY month) AS prev_month`.
3. Финал: `month, rev, prev_month, (rev - prev_month) / prev_month * 100 AS mom_pct`.
4. Обработай `NULL` для первого месяца (там нет prev): COALESCE или WHERE prev_month IS NOT NULL — выбор зависит от семантики отчёта.

## Размышление

- Что делать с месяцами без продаж? *Сейчас они вообще не появятся в выборке. Если нужно — JOIN с generate_series календарём (это тема L04-04).*
