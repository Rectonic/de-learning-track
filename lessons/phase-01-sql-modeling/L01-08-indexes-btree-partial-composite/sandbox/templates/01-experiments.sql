-- 5 экспериментов с индексами. Каждый: EXPLAIN ANALYZE без → CREATE INDEX → EXPLAIN ANALYZE с.

-- ============================================================================
-- Эксперимент 1: btree по одной колонке
-- ============================================================================
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE customer_id = 42;

CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id);

EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE customer_id = 42;
-- Ожидаемое: Seq Scan → Index Scan + Bitmap Heap Scan. actual time падает в десятки раз.

-- ============================================================================
-- Эксперимент 2: composite — порядок колонок имеет значение
-- ============================================================================
DROP INDEX IF EXISTS idx_orders_composite_a;
CREATE INDEX idx_orders_composite_a ON orders(customer_id, order_ts);

-- (a) Префиксное использование — composite работает.
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE customer_id = 42 AND order_ts >= now() - INTERVAL '7 days';

-- (b) Только вторая колонка — composite НЕ используется (Postgres < 15) или skip scan (Postgres >= 15).
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE order_ts >= now() - INTERVAL '7 days';

-- Перестрой с обратным порядком и сравни.
DROP INDEX idx_orders_composite_a;
CREATE INDEX idx_orders_composite_b ON orders(order_ts, customer_id);
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE order_ts >= now() - INTERVAL '7 days';
-- Теперь по order_ts работает, но по customer_id отдельно — нет.

-- ============================================================================
-- Эксперимент 3: partial — только активные/completed
-- ============================================================================
DROP INDEX IF EXISTS idx_orders_completed_ts;
CREATE INDEX idx_orders_completed_ts
  ON orders(order_ts)
  WHERE status = 'completed';

EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders
WHERE order_ts >= now() - INTERVAL '30 days'
  AND status = 'completed';
-- Должен использовать idx_orders_completed_ts (index condition: order_ts >= ...).

-- Проверь, что без status='completed' planner не возьмёт partial.
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE order_ts >= now() - INTERVAL '30 days';
-- Используется обычный индекс по order_ts (если он есть) или Seq Scan.

-- Размер: partial обычно 30–70% от full.
SELECT pg_size_pretty(pg_relation_size('idx_orders_completed_ts'));

-- ============================================================================
-- Эксперимент 4: covering (INCLUDE) для index-only scan
-- ============================================================================
DROP INDEX IF EXISTS idx_orders_ts_covering;
CREATE INDEX idx_orders_ts_covering ON orders(order_ts) INCLUDE (customer_id, status);

EXPLAIN (ANALYZE, BUFFERS)
SELECT order_ts, customer_id, status FROM orders WHERE order_ts >= now() - INTERVAL '7 days';
-- Ожидаемое: Index Only Scan using idx_orders_ts_covering. Heap Fetches: 0 (если VACUUM свежий).

-- Если Heap Fetches > 0:
VACUUM (ANALYZE) orders;
-- и снова EXPLAIN — должно стать 0.

-- ============================================================================
-- Эксперимент 5: expression index для функции
-- ============================================================================
DROP INDEX IF EXISTS idx_orders_month;
CREATE INDEX idx_orders_month ON orders((date_trunc('month', order_ts)));

EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE date_trunc('month', order_ts) = date_trunc('month', now());
-- Использует idx_orders_month. Но это обычно хуже, чем переписать predicate как range
-- (см. L01-07/03-fix.sql) — expression index дороже на запись и чувствителен к типу.
