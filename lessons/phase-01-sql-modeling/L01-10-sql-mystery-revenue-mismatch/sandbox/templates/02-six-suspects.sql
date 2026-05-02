-- 6 suspects — по одному запросу на каждую гипотезу.
-- Запусти все, посмотри, какой даёт ненулевой delta.

-- ============================================================================
-- Suspect 1: Dedup mismatch
-- ============================================================================
-- Гипотеза: BI и finance берут разные «представители» из дублей.
SELECT order_id, COUNT(DISTINCT amount_cents) AS amount_variants, COUNT(*) AS rows
FROM raw_orders
WHERE order_ts >= '2026-03-01' AND order_ts < '2026-04-01'
GROUP BY order_id
HAVING COUNT(*) > 1 AND COUNT(DISTINCT amount_cents) > 1;
-- Если строки есть — dedup не детерминистичен.

-- ============================================================================
-- Suspect 2: Timezone offset
-- ============================================================================
-- Гипотеза: один источник считает день в UTC, другой — в local (например Europe/Amsterdam).
SELECT
    SUM(revenue_cents) FILTER (WHERE order_ts AT TIME ZONE 'UTC' >= '2026-03-15' AND order_ts AT TIME ZONE 'UTC' < '2026-03-16') AS utc_15th,
    SUM(revenue_cents) FILTER (WHERE order_ts AT TIME ZONE 'Europe/Amsterdam' >= '2026-03-15' AND order_ts AT TIME ZONE 'Europe/Amsterdam' < '2026-03-16') AS ams_15th
FROM bronze.orders;
-- Если utc_15th <> ams_15th — есть строки на границе суток, которые попадают в разные дни.

-- ============================================================================
-- Suspect 3: Late-arriving fact
-- ============================================================================
-- Гипотеза: заказы с order_ts в марте загрузились в апреле; финансы считают по order_ts, BI — по loaded_at.
SELECT date_trunc('day', order_ts)::date AS order_day,
       date_trunc('day', loaded_at)::date AS load_day,
       COUNT(*) AS rows,
       SUM(amount_cents) AS revenue_cents
FROM bronze.orders
WHERE order_ts >= '2026-03-01' AND order_ts < '2026-04-01'
  AND loaded_at >= '2026-04-01'
GROUP BY 1, 2
ORDER BY revenue_cents DESC;
-- Если есть строки — март-факты пришли в апреле. Зависит от contract'а, считать ли их в марте или апреле.

-- ============================================================================
-- Suspect 4: SCD2 history bug
-- ============================================================================
-- Гипотеза: fact join использует is_current=true, не valid_from/valid_to range.
-- Попробуй пересчитать с правильным temporal join'ом и сравни.
SELECT
    SUM(o.amount_cents) FILTER (WHERE dc_current.country = 'US') AS revenue_via_current,
    SUM(o.amount_cents) FILTER (WHERE dc_history.country = 'US') AS revenue_via_history
FROM bronze.orders o
LEFT JOIN dim_customer dc_current
    ON dc_current.customer_id = o.customer_id AND dc_current.is_current = TRUE
LEFT JOIN dim_customer dc_history
    ON dc_history.customer_id = o.customer_id
   AND o.order_ts >= dc_history.valid_from
   AND (dc_history.valid_to IS NULL OR o.order_ts < dc_history.valid_to)
WHERE o.order_ts >= '2026-03-01' AND o.order_ts < '2026-04-01';
-- Если revenue_via_current <> revenue_via_history — SCD2 history bug. Корректный — history.

-- ============================================================================
-- Suspect 5: Status semantics drift
-- ============================================================================
SELECT status, SUM(amount_cents) AS revenue_cents, COUNT(*) AS orders
FROM bronze.orders
WHERE order_ts >= '2026-03-01' AND order_ts < '2026-04-01'
GROUP BY status
ORDER BY revenue_cents DESC;
-- Если в финансах учитывается shipped, а в BI — нет, увидишь сумму по `shipped` ≈ delta.

-- ============================================================================
-- Suspect 6: Currency conversion
-- ============================================================================
-- Гипотеза: один источник конвертирует в USD по daily fx, другой — по monthly avg.
SELECT
    SUM(amount_cents * fx_daily / 100.0) AS revenue_daily_fx,
    SUM(amount_cents * fx_monthly / 100.0) AS revenue_monthly_fx
FROM bronze.orders o
JOIN fx_daily   fd ON fd.day   = o.order_ts::date AND fd.currency = o.currency
JOIN fx_monthly fm ON fm.month = date_trunc('month', o.order_ts) AND fm.currency = o.currency
WHERE order_ts >= '2026-03-01' AND order_ts < '2026-04-01';
-- Если разница больше 0.5% — currency conversion contract не определён.
