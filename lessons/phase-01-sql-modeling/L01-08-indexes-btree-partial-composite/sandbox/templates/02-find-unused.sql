-- Аудит индексов. Запускать после длительного uptime (минимум неделя).

-- ============================================================================
-- 1. Неиспользуемые индексы (idx_scan = 0) кроме UNIQUE и primary.
-- ============================================================================
SELECT s.schemaname,
       s.relname AS table_name,
       s.indexrelname AS index_name,
       pg_size_pretty(pg_relation_size(s.indexrelid)) AS size,
       s.idx_scan,
       s.idx_tup_read,
       s.idx_tup_fetch
FROM pg_stat_user_indexes s
JOIN pg_index i ON i.indexrelid = s.indexrelid
WHERE s.idx_scan = 0
  AND NOT i.indisunique             -- не трогаем UNIQUE
  AND NOT i.indisprimary            -- не трогаем PK
ORDER BY pg_relation_size(s.indexrelid) DESC;

-- ============================================================================
-- 2. Дубликаты — индексы с одинаковыми колонками.
-- ============================================================================
SELECT
    n.nspname AS schema,
    array_agg(c.relname) AS duplicate_indexes,
    pg_get_indexdef(MIN(i.indexrelid)) AS sample_def
FROM pg_index i
JOIN pg_class c ON c.oid = i.indexrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname NOT IN ('pg_catalog','information_schema')
GROUP BY n.nspname, i.indrelid, i.indkey::text
HAVING COUNT(*) > 1;

-- ============================================================================
-- 3. Размер индексов на таблице — топ-10.
-- ============================================================================
SELECT s.indexrelname,
       pg_size_pretty(pg_relation_size(s.indexrelid)) AS size,
       s.idx_scan
FROM pg_stat_user_indexes s
WHERE s.relname = 'orders'
ORDER BY pg_relation_size(s.indexrelid) DESC
LIMIT 10;

-- ============================================================================
-- 4. Bloat — приблизительная оценка через pg_stat (точное — pgstattuple).
-- ============================================================================
-- Для production используй pgstattuple extension, тут — только грубая идея.
SELECT relname, n_dead_tup, n_live_tup,
       round(n_dead_tup::numeric * 100 / NULLIF(n_live_tup + n_dead_tup, 0), 2) AS dead_pct
FROM pg_stat_user_tables
WHERE n_dead_tup > 1000
ORDER BY dead_pct DESC NULLS LAST;
