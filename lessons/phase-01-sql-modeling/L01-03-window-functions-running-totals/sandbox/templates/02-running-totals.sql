-- Daily revenue + running total + rolling 7d avg.

WITH daily AS (
    SELECT
        order_ts::date AS d,
        sum(amount_cents) AS daily_cents
    FROM orders
    WHERE status NOT IN ('cancelled', 'returned')
    GROUP BY order_ts::date
)
SELECT
    d,
    daily_cents / 100.0 AS daily,
    sum(daily_cents) OVER (
        ORDER BY d
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) / 100.0 AS running_total,
    avg(daily_cents) OVER (
        ORDER BY d
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) / 100.0 AS rolling_7d_avg
FROM daily
ORDER BY d;
