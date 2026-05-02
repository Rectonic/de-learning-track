-- Invariants для SCD2. Если хоть один из этих запросов вернул > 0 строк — таблица сломана.

-- ============================================================================
-- Invariant 1: Не более одной "текущей" версии на natural key.
-- ============================================================================
-- Должно быть 0 строк.
SELECT customer_id, COUNT(*) AS current_versions
FROM dim_customer
WHERE is_current = TRUE
GROUP BY customer_id
HAVING COUNT(*) > 1;

-- ============================================================================
-- Invariant 2: Ровно одна "текущая" версия на каждого живого customer.
-- ============================================================================
-- Возвращает customer_id из source, у которых нет current row в dim.
-- Должно быть 0 строк (если все активные клиенты должны быть представлены).
SELECT c.customer_id
FROM customers c
LEFT JOIN dim_customer dc
  ON dc.customer_id = c.customer_id AND dc.is_current = TRUE
WHERE dc.customer_id IS NULL;

-- ============================================================================
-- Invariant 3: История непрерывна — valid_to следующей версии = valid_from предыдущей.
-- ============================================================================
-- Сравниваем valid_to с valid_from следующей записи через LEAD.
-- Должно быть 0 строк.
WITH ordered AS (
    SELECT customer_id, valid_from, valid_to, is_current,
           LEAD(valid_from) OVER (PARTITION BY customer_id ORDER BY valid_from) AS next_valid_from
    FROM dim_customer
)
SELECT customer_id, valid_from, valid_to, next_valid_from
FROM ordered
WHERE valid_to IS NOT NULL
  AND next_valid_from IS NOT NULL
  AND valid_to <> next_valid_from;

-- ============================================================================
-- Invariant 4: is_current = TRUE <=> valid_to IS NULL.
-- ============================================================================
-- Должно быть 0 строк.
SELECT customer_sk, customer_id, is_current, valid_to
FROM dim_customer
WHERE (is_current = TRUE  AND valid_to IS NOT NULL)
   OR (is_current = FALSE AND valid_to IS NULL);

-- ============================================================================
-- Invariant 5: valid_from < valid_to (не нулевая длительность, нет инверсий).
-- ============================================================================
-- Должно быть 0 строк.
SELECT customer_sk, customer_id, valid_from, valid_to
FROM dim_customer
WHERE valid_to IS NOT NULL
  AND valid_from >= valid_to;
