-- Sessionization: заказы клиента → сессии с таймаутом 30 мин.

WITH events AS (
    SELECT customer_id, order_id, order_ts
    FROM orders
    WHERE status NOT IN ('cancelled')
),
flagged AS (
    SELECT
        customer_id,
        order_id,
        order_ts,
        CASE
            WHEN order_ts - lag(order_ts) OVER w > INTERVAL '30 min'
              OR lag(order_ts) OVER w IS NULL
            THEN 1 ELSE 0
        END AS is_session_start
    FROM events
    WINDOW w AS (PARTITION BY customer_id ORDER BY order_ts)
),
sessioned AS (
    SELECT
        *,
        sum(is_session_start) OVER (PARTITION BY customer_id ORDER BY order_ts) AS session_id
    FROM flagged
)
SELECT
    customer_id,
    session_id,
    min(order_ts) AS session_start,
    max(order_ts) AS session_end,
    max(order_ts) - min(order_ts) AS session_duration,
    count(*) AS events_in_session
FROM sessioned
GROUP BY customer_id, session_id
ORDER BY customer_id, session_id;
