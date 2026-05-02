-- Baseline: бизнес-вопрос — топ-10 SKU по выручке за последний месяц.
-- Этот запрос написан правильно: sargable predicate, индекс по order_ts ожидается, простой Hash Join.

EXPLAIN (ANALYZE, BUFFERS)
SELECT p.sku,
       p.name,
       SUM(oi.amount_cents) AS revenue_cents
FROM order_items oi
JOIN orders   o ON o.order_id   = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.order_ts >= now() - INTERVAL '30 days'
  AND o.status   = 'completed'
GROUP BY p.sku, p.name
ORDER BY revenue_cents DESC
LIMIT 10;

-- Ожидаемый план (после CREATE INDEX из 03-fix.sql):
-- Limit
--   -> Sort
--      -> HashAggregate
--         -> Hash Join (orders × order_items × products)
--            -> Index Scan on orders (order_ts >= ...)
--            -> Hash on order_items
--            -> Hash on products
