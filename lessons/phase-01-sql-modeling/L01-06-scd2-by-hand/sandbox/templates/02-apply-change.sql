-- Apply changes: симулируем "Ada Lovelace переехала из GB в NL 2026-04-15".

BEGIN;

-- Симулируем изменение в source.
UPDATE customers SET country = 'NL' WHERE customer_id = 1;

-- Apply changes к dim_customer:

-- 1. Закрыть текущую версию.
UPDATE dim_customer
SET valid_to = '2026-04-15 00:00:00+00',
    is_current = FALSE
WHERE customer_id = 1
  AND is_current = TRUE
  AND country IS DISTINCT FROM 'NL';

-- 2. Открыть новую версию.
INSERT INTO dim_customer (customer_id, email, first_name, last_name, country, valid_from, valid_to, is_current)
SELECT customer_id, email, first_name, last_name, country, '2026-04-15 00:00:00+00'::timestamptz, NULL, TRUE
FROM customers
WHERE customer_id = 1
  AND NOT EXISTS (
      SELECT 1 FROM dim_customer dc
      WHERE dc.customer_id = customers.customer_id
        AND dc.country = customers.country
        AND dc.is_current = TRUE
  );

COMMIT;

-- Проверь:
SELECT customer_id, country, valid_from, valid_to, is_current
FROM dim_customer
WHERE customer_id = 1
ORDER BY valid_from;
