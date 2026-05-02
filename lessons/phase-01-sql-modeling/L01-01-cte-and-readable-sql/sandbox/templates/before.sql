-- BEFORE: уродливый nested SELECT, всё в одном запросе.
-- Цель: топ-10 SKU по выручке за 2026-Q1, по странам.

SELECT country, sku, rev_cents / 100.0 AS revenue_eur
FROM (
    SELECT country, sku, rev_cents,
           row_number() OVER (PARTITION BY country ORDER BY rev_cents DESC) AS rk
    FROM (
        SELECT c.country, p.sku, sum(oi.qty * oi.unit_price_cents) AS rev_cents
        FROM (
            SELECT * FROM orders
            WHERE order_ts >= '2026-01-01' AND order_ts < '2026-04-01'
              AND status NOT IN ('cancelled', 'returned')
        ) o
        JOIN customers c USING (customer_id)
        JOIN order_items oi USING (order_id)
        JOIN products p USING (product_id)
        GROUP BY c.country, p.sku
    ) agg
) ranked
WHERE rk <= 10
ORDER BY country, rk;
