-- AFTER: то же самое в CTE-форме.
-- Каждый CTE — именованная сущность с понятным грейном.

WITH
-- Заказы Q1 2026, исключая отменённые и возвраты.
orders_2026q1 AS (
    SELECT *
    FROM orders
    WHERE order_ts >= '2026-01-01' AND order_ts < '2026-04-01'
      AND status NOT IN ('cancelled', 'returned')
),

-- Линии заказов с привязкой к стране клиента и SKU продукта.
order_lines_with_country AS (
    SELECT
        c.country,
        p.sku,
        oi.qty,
        oi.unit_price_cents
    FROM orders_2026q1 o
    JOIN customers   c  USING (customer_id)
    JOIN order_items oi USING (order_id)
    JOIN products    p  USING (product_id)
),

-- Выручка по country × sku.
revenue_by_country_sku AS (
    SELECT
        country,
        sku,
        sum(qty * unit_price_cents) AS rev_cents
    FROM order_lines_with_country
    GROUP BY country, sku
),

-- Ранжирование внутри страны.
ranked AS (
    SELECT
        *,
        row_number() OVER (PARTITION BY country ORDER BY rev_cents DESC) AS rk
    FROM revenue_by_country_sku
)

SELECT country, sku, rev_cents / 100.0 AS revenue_eur
FROM ranked
WHERE rk <= 10
ORDER BY country, rk;
