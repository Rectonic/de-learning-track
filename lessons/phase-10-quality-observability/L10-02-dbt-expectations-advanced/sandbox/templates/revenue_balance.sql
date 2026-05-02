-- tests/singular/revenue_balance.sql
-- Fail если total revenue в fct_orders отличается от sum(order_items.price * quantity)
-- больше чем на 0.01 (cents).

WITH orders AS (
    SELECT order_id, sum(amount) AS amount
    FROM {{ ref('fct_orders') }}
    WHERE order_date >= current_date - interval '7 days'
    GROUP BY order_id
),
items AS (
    SELECT order_id, sum(price * quantity) AS amount
    FROM {{ ref('fct_order_items') }}
    WHERE order_date >= current_date - interval '7 days'
    GROUP BY order_id
)
SELECT
    o.order_id,
    o.amount      AS orders_amount,
    i.amount      AS items_amount,
    abs(o.amount - i.amount) AS diff
FROM orders o
JOIN items i USING (order_id)
WHERE abs(o.amount - i.amount) > 0.01
