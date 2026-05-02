-- Канонический dedup pattern с tiebreaker chain.

-- ============================================================================
-- Source priority: kafka > erp > csv (lower число = выше приоритет)
-- ============================================================================
WITH source_priority AS (
    SELECT 'kafka' AS src, 1 AS priority
    UNION ALL SELECT 'erp', 2
    UNION ALL SELECT 'csv', 3
),
ranked AS (
    SELECT
        ro.*,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY updated_at DESC,           -- (1) самое свежее обновление
                     loaded_at  DESC,           -- (2) если updated_at одинаков
                     sp.priority ASC,           -- (3) приоритет источника
                     ro.source_id ASC           -- (4) детерминистский tiebreaker
        ) AS rn
    FROM raw_orders ro
    LEFT JOIN source_priority sp ON sp.src = ro.source_id
)
SELECT order_id, customer_id, amount_cents, status, updated_at, loaded_at, source_id
FROM ranked
WHERE rn = 1
ORDER BY order_id;

-- ============================================================================
-- Проверка
-- ============================================================================
-- Должно быть 4 строки (по одной на каждый order_id 1001..1004).
-- Для 1003 status = 'refunded' (взяли свежий updated_at).
-- Для 1004 amount_cents = 7500 (kafka приоритетнее erp).

-- Для conflicting (1004) дополнительно зафиксируй DQ alert:
INSERT INTO data_quality_alerts (rule, entity_id, detail, detected_at)
SELECT 'dedup.conflicting_amount',
       order_id::text,
       json_build_object('variants', COUNT(DISTINCT amount_cents)),
       now()
FROM raw_orders
GROUP BY order_id, updated_at
HAVING COUNT(DISTINCT amount_cents) > 1
ON CONFLICT DO NOTHING;
-- (нужна предварительно созданная data_quality_alerts таблица)
