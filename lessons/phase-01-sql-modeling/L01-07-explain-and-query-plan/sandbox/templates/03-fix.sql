-- Fix для slow-query из 02. По шагам.

-- Шаг 1. Индекс по order_ts (sargable range queries).
CREATE INDEX IF NOT EXISTS idx_orders_order_ts ON orders(order_ts);

-- Шаг 2. Обновить статистику после вставки большого объёма (если есть).
ANALYZE orders;
ANALYZE order_items;

-- Шаг 3. Переписать предикат: убрать функцию на колонке, использовать range.
-- Было: WHERE date_trunc('month', order_ts) = date_trunc('month', now())
-- Стало:

EXPLAIN (ANALYZE, BUFFERS)
SELECT p.sku,
       p.name,
       SUM(oi.amount_cents) AS revenue_cents
FROM order_items oi
JOIN orders   o ON o.order_id   = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.order_ts >= date_trunc('month', now())
  AND o.order_ts <  date_trunc('month', now()) + INTERVAL '1 month'
  AND o.status   = 'completed'
GROUP BY p.sku, p.name
ORDER BY revenue_cents DESC
LIMIT 10;

-- Альтернатива: если запросы часто фильтруют по completed заказам, partial index.
CREATE INDEX IF NOT EXISTS idx_orders_completed_ts
  ON orders(order_ts)
  WHERE status = 'completed';

-- После создания partial index выполни запрос снова — план должен использовать idx_orders_completed_ts.
