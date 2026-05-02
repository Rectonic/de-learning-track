-- L09-04 — Athena: daily summary с использованием partition projection.
-- Запускать в workgroup `retail360-dev`. Сканирует только partition order_date в WHERE.

SELECT order_date,
       country,
       COUNT(*)            AS orders_count,
       SUM(amount)         AS gmv,
       AVG(amount)         AS aov,
       APPROX_DISTINCT(user_id) AS unique_users
FROM   retail360.orders_silver
WHERE  order_date BETWEEN DATE '2026-04-21' AND DATE '2026-04-27'
  AND  country IN ('US', 'CA', 'UK')
GROUP  BY order_date, country
ORDER  BY order_date, country;

-- Анти-паттерн (НЕ запускать без необходимости):
-- SELECT * FROM retail360.orders_silver;   -- full scan, может стоить много
