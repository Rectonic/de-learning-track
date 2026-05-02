-- DuckDB queries against MinIO bucket. Equivalent to Athena.

INSTALL httpfs;
LOAD httpfs;

SET s3_endpoint = 'localhost:9000';
SET s3_access_key_id = 'minioadmin';
SET s3_secret_access_key = 'minioadmin';
SET s3_use_ssl = false;
SET s3_url_style = 'path';

-- Daily revenue
SELECT
    order_date,
    COUNT(*) AS orders,
    SUM(amount_cents) / 100.0 AS revenue_usd
FROM read_parquet('s3://bronze/orders/**/*.parquet', hive_partitioning=true)
WHERE order_date BETWEEN DATE '2026-04-01' AND DATE '2026-04-30'
GROUP BY order_date
ORDER BY order_date;

-- Top customers
SELECT
    customer_id,
    COUNT(*) AS order_count,
    SUM(amount_cents) / 100.0 AS total_usd
FROM read_parquet('s3://bronze/orders/**/*.parquet', hive_partitioning=true)
WHERE order_date >= DATE '2026-04-01'
GROUP BY customer_id
ORDER BY total_usd DESC
LIMIT 20;

-- EXPLAIN to verify partition pruning
EXPLAIN
SELECT COUNT(*) FROM read_parquet('s3://bronze/orders/**/*.parquet', hive_partitioning=true)
WHERE order_date = DATE '2026-04-15';
