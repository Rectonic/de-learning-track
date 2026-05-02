# Exercise 02 — построй fct_orders из source

1. Накатить `templates/star-schema.sql` (psql).
2. Заполни `dim_date` через generate_series (см. README L01-05, раздел dim_date).
3. Заполни `dim_product` из source `products` (один-в-один, type 1).
4. Заполни `dim_customer` как SCD2: для существующих клиентов — `valid_from = signup_ts`, `valid_to = NULL`, `is_current = true` (история пока не накопилась).
5. Заполни `fct_orders` через JOIN source.orders + order_items с dim'ами по surrogate keys на момент order_ts.
6. Тест grain: `SELECT order_id, order_line_no, count(*) FROM fct_orders GROUP BY 1,2 HAVING count(*) > 1` → должен вернуть 0 строк.
7. Тест revenue: `sum(amount_cents) / 100` в fct совпадает с source `orders.amount_cents`.

## Размышление

- Что произошло бы, если бы ты делал JOIN dim_customer без условия `WHERE is_current` или `WHERE order_ts BETWEEN valid_from AND coalesce(valid_to, '2099')`? *Дублирование fact-строк (если у customer 2 версии в SCD2). Это самый частый баг при работе с SCD.*
