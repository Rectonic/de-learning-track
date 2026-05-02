-- Анти-паттерн: DISTINCT — почему он редко правильный ответ.

-- Попытка 1: SELECT DISTINCT.
-- Сработает только для ТОЧНЫХ дублей (1001), все остальные останутся.
SELECT DISTINCT * FROM raw_orders ORDER BY order_id;
-- Получим: 1001 (1 строка), 1002 (2 строки!), 1003 (2 строки!), 1004 (2 строки!).

-- Попытка 2: GROUP BY бизнес-ключом — теряем колонки!
-- Этот запрос компилируется, но ему нужны агрегаты, и любая агрегация теряет связь между колонками.
SELECT order_id,
       MAX(updated_at)        AS updated_at,
       MAX(amount_cents)      AS amount_cents,    -- ← из какой строки этот amount?
       MAX(status)            AS status            -- ← из какой строки этот status?
FROM raw_orders
GROUP BY order_id;
-- Проблема: MAX(amount) и MAX(status) могут прийти из РАЗНЫХ строк! Бессмысленный микс.

-- Попытка 3: SELECT DISTINCT ON (Postgres-specific syntax) — почти правильно, но...
SELECT DISTINCT ON (order_id) *
FROM raw_orders
ORDER BY order_id, updated_at DESC, loaded_at DESC;
-- Работает! Но: (1) Postgres-specific (нет в Snowflake/BigQuery), (2) tiebreaker chain зашит в ORDER BY,
-- читать сложнее, чем явный ROW_NUMBER. Используй ROW_NUMBER для cross-DB переносимости.

-- Вывод: DISTINCT — только для true exact duplicates.
-- Для всего остального — ROW_NUMBER + tiebreaker chain (см. 02-row-number-pattern.sql).
