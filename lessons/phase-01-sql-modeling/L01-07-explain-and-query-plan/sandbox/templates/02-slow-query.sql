-- Slow query: тот же бизнес-вопрос, но в нём 3 анти-паттерна.
-- Прежде чем смотреть в 03-fix.sql, попробуй найти их сам через EXPLAIN ANALYZE.

EXPLAIN (ANALYZE, BUFFERS)
SELECT p.sku,
       p.name,
       SUM(oi.amount_cents) AS revenue_cents
FROM order_items oi
JOIN orders   o ON o.order_id   = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE date_trunc('month', o.order_ts) = date_trunc('month', now())   -- (1) функция на колонке
  AND o.status::text LIKE 'comp%'                                      -- (2) implicit cast + leading wildcard
  AND oi.amount_cents > 0
ORDER BY revenue_cents DESC
LIMIT 10;
-- (3) GROUP BY забыт → Postgres всё равно даст ошибку, либо если убрать ORDER/LIMIT — даст странный план.

-- Гипотезы:
-- (1) date_trunc('month', order_ts) делает индекс по order_ts бесполезным.
--     План покажет Seq Scan вместо Index Scan.
-- (2) status::text LIKE 'comp%' — цена сравнения растёт и selectivity не оценивается.
--     Лучше: status = 'completed' (равенство).
-- (3) Отсутствующий GROUP BY — синтаксическая ошибка в Postgres строгом режиме. Это реальный баг копипасты.

-- Замечание: если у тебя нет CREATE INDEX на orders(order_ts), оба запроса будут Seq Scan.
-- Создай индекс из 03-fix.sql и сравни планы 01-baseline.sql vs 02-slow-query.sql на одном индексе.
