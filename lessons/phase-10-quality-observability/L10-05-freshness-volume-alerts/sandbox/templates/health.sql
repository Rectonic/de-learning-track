-- L10-05 — health.sql: freshness check для ключевых таблиц.
-- Запуск: каждые 30 минут через Airflow.
-- Результат: пишется в data_quality.freshness_history.

CREATE SCHEMA IF NOT EXISTS data_quality;

CREATE TABLE IF NOT EXISTS data_quality.freshness_history (
    checked_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    table_name      TEXT NOT NULL,
    last_event_time TIMESTAMPTZ,
    minutes_stale   NUMERIC(10, 2),
    threshold_min   INTEGER NOT NULL,
    severity        TEXT NOT NULL,
    PRIMARY KEY (checked_at, table_name)
);

WITH thresholds AS (
    SELECT * FROM (VALUES
        ('fct_orders',          60,  'P1'),
        ('fct_order_items',     60,  'P1'),
        ('dim_customers',       240, 'P2'),
        ('mart_revenue_daily',  90,  'P0'),
        ('stg_orders',          30,  'P2')
    ) AS t(table_name, threshold_min, base_severity)
),
measurements AS (
    SELECT 'fct_orders'           AS table_name, MAX(event_time) AS last_event_time FROM warehouse.fct_orders
    UNION ALL
    SELECT 'fct_order_items',                    MAX(event_time)                    FROM warehouse.fct_order_items
    UNION ALL
    SELECT 'dim_customers',                      MAX(updated_at)                    FROM warehouse.dim_customers
    UNION ALL
    SELECT 'mart_revenue_daily',                 MAX(report_date)::TIMESTAMPTZ      FROM warehouse.mart_revenue_daily
    UNION ALL
    SELECT 'stg_orders',                         MAX(loaded_at)                     FROM warehouse.stg_orders
),
calc AS (
    SELECT
        m.table_name,
        m.last_event_time,
        EXTRACT(EPOCH FROM (now() - m.last_event_time)) / 60.0 AS minutes_stale,
        t.threshold_min,
        CASE
            WHEN m.last_event_time IS NULL THEN t.base_severity
            WHEN EXTRACT(EPOCH FROM (now() - m.last_event_time)) / 60.0 > t.threshold_min * 2 THEN t.base_severity
            WHEN EXTRACT(EPOCH FROM (now() - m.last_event_time)) / 60.0 > t.threshold_min     THEN 'P3'
            ELSE 'OK'
        END AS severity
    FROM measurements m
    JOIN thresholds  t USING (table_name)
)
INSERT INTO data_quality.freshness_history (table_name, last_event_time, minutes_stale, threshold_min, severity)
SELECT table_name, last_event_time, minutes_stale, threshold_min, severity
FROM calc;

-- Текущий снимок для алертера:
SELECT *
FROM data_quality.freshness_history
WHERE checked_at = (SELECT MAX(checked_at) FROM data_quality.freshness_history)
  AND severity != 'OK'
ORDER BY severity;  -- P0 first
