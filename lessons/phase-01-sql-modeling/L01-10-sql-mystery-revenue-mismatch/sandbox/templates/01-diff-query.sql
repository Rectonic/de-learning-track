-- Diff-шаблон. Адаптируй под свой случай.
-- Левая сторона = твой расчёт (BI/dashboard), правая = эталон (finance export).

-- Предположение: оба источника имеют (day, country, status, revenue_cents).

-- ============================================================================
-- 1. Suma по месяцу — есть ли расхождение в принципе?
-- ============================================================================
WITH bi AS (
    SELECT date_trunc('month', day) AS mo,
           SUM(revenue_cents) AS bi_sum
    FROM gold.fct_orders_daily
    WHERE day >= '2026-03-01' AND day < '2026-04-01'
    GROUP BY 1
),
fin AS (
    SELECT date_trunc('month', day) AS mo,
           SUM(revenue_cents) AS fin_sum
    FROM finance_export
    WHERE day >= '2026-03-01' AND day < '2026-04-01'
    GROUP BY 1
)
SELECT bi.mo, bi.bi_sum, fin.fin_sum, fin.fin_sum - bi.bi_sum AS delta
FROM bi FULL OUTER JOIN fin USING (mo);

-- ============================================================================
-- 2. По дню — какой день максимально расходится?
-- ============================================================================
SELECT bi.day,
       bi.bi_sum,
       fin.fin_sum,
       fin.fin_sum - bi.bi_sum AS delta
FROM (
    SELECT day, SUM(revenue_cents) AS bi_sum
    FROM gold.fct_orders_daily
    WHERE day >= '2026-03-01' AND day < '2026-04-01'
    GROUP BY day
) bi
FULL OUTER JOIN (
    SELECT day, SUM(revenue_cents) AS fin_sum
    FROM finance_export
    WHERE day >= '2026-03-01' AND day < '2026-04-01'
    GROUP BY day
) fin USING (day)
ORDER BY ABS(COALESCE(fin.fin_sum, 0) - COALESCE(bi.bi_sum, 0)) DESC
LIMIT 10;

-- ============================================================================
-- 3. На worst day — по странам и статусам.
-- ============================================================================
\set worst_day '2026-03-15'

WITH bi AS (
    SELECT country, status, SUM(revenue_cents) AS bi_sum
    FROM gold.fct_orders_daily
    WHERE day = :'worst_day'
    GROUP BY country, status
),
fin AS (
    SELECT country, status, SUM(revenue_cents) AS fin_sum
    FROM finance_export
    WHERE day = :'worst_day'
    GROUP BY country, status
)
SELECT COALESCE(bi.country, fin.country) AS country,
       COALESCE(bi.status,  fin.status)  AS status,
       bi.bi_sum,
       fin.fin_sum,
       COALESCE(fin.fin_sum, 0) - COALESCE(bi.bi_sum, 0) AS delta
FROM bi FULL OUTER JOIN fin USING (country, status)
WHERE COALESCE(bi.bi_sum, 0) <> COALESCE(fin.fin_sum, 0)
ORDER BY ABS(COALESCE(fin.fin_sum, 0) - COALESCE(bi.bi_sum, 0)) DESC;
