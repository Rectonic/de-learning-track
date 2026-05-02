-- Дни между заказами одного клиента + сравнение сумм.

WITH ordered AS (
    SELECT
        customer_id,
        order_id,
        order_ts,
        amount_cents
    FROM orders
    WHERE status NOT IN ('cancelled')
)
SELECT
    customer_id,
    order_id,
    order_ts,
    amount_cents / 100.0 AS amount,
    lag(amount_cents) OVER w / 100.0 AS prev_amount,
    (order_ts - lag(order_ts) OVER w) AS gap_since_prev,
    amount_cents - lag(amount_cents) OVER w AS delta_cents
FROM ordered
WINDOW w AS (PARTITION BY customer_id ORDER BY order_ts)
ORDER BY customer_id, order_ts;
