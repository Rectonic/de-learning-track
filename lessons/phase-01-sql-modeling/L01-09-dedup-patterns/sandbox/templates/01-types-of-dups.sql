-- Fixture: создаём 4 типа дублей в raw_orders и пишем запросы для их обнаружения.

-- ============================================================================
-- Setup
-- ============================================================================
CREATE TABLE IF NOT EXISTS raw_orders (
    order_id        BIGINT,
    customer_id     BIGINT,
    amount_cents    BIGINT,
    status          TEXT,
    updated_at      TIMESTAMPTZ,
    loaded_at       TIMESTAMPTZ DEFAULT now(),
    source_id       TEXT
);

-- Очисти предыдущие данные.
TRUNCATE raw_orders;

-- (1) EXACT duplicate — идентичные строки (retry producer).
INSERT INTO raw_orders VALUES
(1001, 42, 12000, 'completed', '2026-04-20 10:00:00+00', '2026-04-20 10:00:01+00', 'kafka'),
(1001, 42, 12000, 'completed', '2026-04-20 10:00:00+00', '2026-04-20 10:00:01+00', 'kafka');

-- (2) SOFT duplicate — один business key, разный loaded_at.
INSERT INTO raw_orders VALUES
(1002, 43, 8500, 'completed', '2026-04-20 11:00:00+00', '2026-04-20 11:00:05+00', 'kafka'),
(1002, 43, 8500, 'completed', '2026-04-20 11:00:00+00', '2026-04-20 11:01:30+00', 'kafka');

-- (3) LATE UPDATE — обновление пришло позже (status стал refunded).
INSERT INTO raw_orders VALUES
(1003, 44, 5000, 'completed', '2026-04-20 12:00:00+00', '2026-04-20 12:00:01+00', 'kafka'),
(1003, 44, 5000, 'refunded',  '2026-04-21 09:00:00+00', '2026-04-21 09:00:02+00', 'kafka');

-- (4) CONFLICTING — один key, разные amount (это не дубль, это баг!).
INSERT INTO raw_orders VALUES
(1004, 45, 7500, 'completed', '2026-04-20 13:00:00+00', '2026-04-20 13:00:01+00', 'kafka'),
(1004, 45, 9999, 'completed', '2026-04-20 13:00:00+00', '2026-04-20 13:00:01+00', 'erp');

-- ============================================================================
-- Обнаружение каждого типа
-- ============================================================================

-- (1) Exact: count(*) > 1 в group by всеми колонками.
SELECT order_id, customer_id, amount_cents, status, updated_at, loaded_at, source_id, COUNT(*) AS dup_count
FROM raw_orders
GROUP BY 1,2,3,4,5,6,7
HAVING COUNT(*) > 1;

-- (2) Soft: один business key, ≥2 версии.
SELECT order_id, COUNT(*) AS versions
FROM raw_orders
GROUP BY order_id
HAVING COUNT(*) > 1;
-- покажет 1002, 1003, 1004.

-- (3) Late update: один key + разный updated_at (значит был новый event).
SELECT order_id, COUNT(DISTINCT updated_at) AS update_versions
FROM raw_orders
GROUP BY order_id
HAVING COUNT(DISTINCT updated_at) > 1;
-- покажет 1003.

-- (4) Conflicting: один key + одинаковый updated_at + разный amount.
SELECT order_id, MIN(amount_cents), MAX(amount_cents), COUNT(DISTINCT amount_cents) AS variants
FROM raw_orders
GROUP BY order_id, updated_at
HAVING COUNT(DISTINCT amount_cents) > 1;
-- покажет 1004 — должен попадать в DQ alert!
