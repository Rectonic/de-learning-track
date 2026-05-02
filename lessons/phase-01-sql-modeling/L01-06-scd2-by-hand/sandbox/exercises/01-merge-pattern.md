# Exercise 01 — SCD2 через MERGE (Postgres 15+)

## Контекст
Apply-changes из `02-apply-change.sql` сделан двумя отдельными командами (UPDATE + INSERT). В реальной системе это часто пишут через `MERGE` — единый statement, ближе к dbt-snapshot и к тому, что делают Snowflake / BigQuery / Iceberg.

Цель упражнения — переписать алгоритм через `MERGE` и понять, что именно идёт по тем же rails (close current → open new), просто упаковано иначе.

## Задание

1. Подними sandbox (`make up && make seed`).
2. Удали лишние версии (если уже игрался с 02-apply-change), чтобы остаться в чистом состоянии:
   ```sql
   DELETE FROM dim_customer;
   ```
   и заново прогони `01-init-dim.sql`.
3. Симулируй изменение в source: `UPDATE customers SET country = 'NL' WHERE customer_id = 1;`.
4. Напиши `MERGE` запрос, который:
   - закрывает текущую версию (UPDATE), если country изменилась;
   - вставляет новую версию (INSERT), если country новая;
   - ничего не делает, если country совпадает с текущей версией.
5. Проверь все 5 invariants из `03-invariants.sql`.

## Подсказка по структуре MERGE

```sql
MERGE INTO dim_customer dc
USING (
    SELECT customer_id, email, first_name, last_name, country
    FROM customers
) src
ON dc.customer_id = src.customer_id
   AND dc.is_current = TRUE
WHEN MATCHED AND dc.country IS DISTINCT FROM src.country THEN
    UPDATE SET valid_to = now(), is_current = FALSE
WHEN NOT MATCHED THEN
    INSERT (customer_id, email, first_name, last_name, country, valid_from, valid_to, is_current)
    VALUES (src.customer_id, src.email, src.first_name, src.last_name, src.country, now(), NULL, TRUE);
```

**Внимание:** этот MERGE закрывает старую версию, но НЕ открывает новую — `WHEN NOT MATCHED` срабатывает только если в `dim` нет ни одной строки с этим `customer_id` и `is_current = TRUE`. После UPDATE такая строка действительно становится `is_current = FALSE`, но MERGE не пере-обрабатывает источник в том же statement.

Поэтому SCD2 через MERGE традиционно делается в **два прохода**:
- Pass 1: MERGE для close-current (UPDATE existing).
- Pass 2: INSERT для open-new (новая версия для всех, у кого после Pass 1 нет current row).

Либо одним statement, но с трюком: source-CTE возвращает каждую изменённую строку дважды — один раз для UPDATE, один раз для INSERT. Это нативный паттерн в Snowflake / Databricks (там есть `WHEN NOT MATCHED BY SOURCE`).

## Вопросы для рефлексии (запиши в gap log)

1. В чём преимущество MERGE над UPDATE+INSERT в `02-apply-change.sql`? (atomicity? читаемость? производительность?)
2. Что произойдёт с MERGE, если source имеет дубли по `customer_id`? (подсказка: `cardinality violation`)
3. Когда MERGE проигрывает: представь, что в source 10M строк и из них 100 изменилось. Что эффективнее — два прохода или один MERGE? (план запроса покажет — `EXPLAIN`).
4. Как сделать MERGE идемпотентным при повторном запуске на той же snapshot source-таблицы? (подсказка: condition `IS DISTINCT FROM`).

## Bonus

Сравни с тем, как dbt делает snapshots ([dbt docs — snapshots](https://docs.getdbt.com/docs/build/snapshots)). dbt использует **timestamp** или **check** strategy и переписывает merge под капотом. После этого упражнения легче читать сгенерированный dbt SQL.
