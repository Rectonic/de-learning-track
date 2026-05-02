-- L10-05 — volume_anomaly.sql: 14-day rolling baseline + 3-sigma anomaly detection.
-- Учитывает день недели (чтобы weekend не давал false positives).

WITH daily AS (
    SELECT
        DATE(event_time) AS d,
        EXTRACT(DOW FROM event_time)::INT AS dow,  -- 0=Sun, 6=Sat
        COUNT(*) AS rows
    FROM warehouse.fct_orders
    WHERE event_time >= CURRENT_DATE - INTERVAL '15 days'
      AND event_time <  CURRENT_DATE + INTERVAL '1 day'
    GROUP BY 1, 2
),
baseline AS (
    -- mu и sigma per day-of-week, exclusive текущего дня
    SELECT
        dow,
        AVG(rows)    AS mu,
        STDDEV(rows) AS sigma,
        COUNT(*)     AS sample_size
    FROM daily
    WHERE d < CURRENT_DATE
    GROUP BY dow
),
today AS (
    SELECT * FROM daily WHERE d = CURRENT_DATE
)
SELECT
    t.d,
    t.dow,
    t.rows AS today_rows,
    ROUND(b.mu, 0)    AS baseline_mu,
    ROUND(b.sigma, 0) AS baseline_sigma,
    b.sample_size,
    ROUND(b.mu - 3 * b.sigma, 0) AS lower_bound,
    ROUND(b.mu + 3 * b.sigma, 0) AS upper_bound,
    CASE
        WHEN b.sample_size < 7         THEN 'INSUFFICIENT_HISTORY'
        WHEN t.rows = 0                THEN 'ZERO_ROWS'
        WHEN t.rows < b.mu - 3 * b.sigma THEN 'LOW_ANOMALY'
        WHEN t.rows > b.mu + 3 * b.sigma THEN 'HIGH_ANOMALY'
        ELSE 'OK'
    END AS status,
    -- severity для роутинга
    CASE
        WHEN t.rows = 0                                  THEN 'P0'
        WHEN t.rows < b.mu - 3 * b.sigma                 THEN 'P1'
        WHEN t.rows < b.mu - 2 * b.sigma                 THEN 'P2'
        WHEN t.rows > b.mu + 3 * b.sigma                 THEN 'P2'  -- spike тоже подозрительно
        ELSE NULL
    END AS severity
FROM today t
LEFT JOIN baseline b USING (dow);

-- Hysteresis check: alert только если 2 дня подряд вне bounds
-- (защита от флапов на праздниках)
WITH last_2 AS (
    SELECT DATE(event_time) AS d, COUNT(*) AS rows
    FROM warehouse.fct_orders
    WHERE event_time >= CURRENT_DATE - INTERVAL '2 days'
    GROUP BY 1
),
both_low AS (
    SELECT COUNT(*) AS days_below_baseline
    FROM last_2
    WHERE rows < (SELECT mu - 3 * sigma FROM baseline WHERE dow = 1)  -- example
)
SELECT
    days_below_baseline,
    CASE WHEN days_below_baseline >= 2 THEN 'CONFIRMED_DROP' ELSE 'TRANSIENT' END AS classification
FROM both_low;
