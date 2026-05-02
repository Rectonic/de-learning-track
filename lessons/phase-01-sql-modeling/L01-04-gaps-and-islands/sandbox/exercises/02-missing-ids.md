# Exercise 02 — missing order IDs

Найди все «дыры» в нумерации order_id (если такие есть после удалений).

## Подход 1 — generate_series

```sql
WITH range_cte AS (
    SELECT generate_series(min(order_id), max(order_id)) AS expected_id
    FROM orders
)
SELECT expected_id
FROM range_cte
LEFT JOIN orders o ON o.order_id = expected_id
WHERE o.order_id IS NULL;
```

## Подход 2 — lag

```sql
WITH ordered AS (
    SELECT order_id, lag(order_id) OVER (ORDER BY order_id) AS prev_id
    FROM orders
)
SELECT prev_id + 1 AS gap_start, order_id - 1 AS gap_end
FROM ordered
WHERE order_id - prev_id > 1;
```

Второй вариант возвращает диапазоны, не отдельные ID — иногда удобнее для отчёта.

## Размышление

- Какой подход быстрее на 100M строк? *Generate_series требует full LEFT JOIN. Lag — один проход, но возвращает диапазоны. Профилируй на своих данных через EXPLAIN ANALYZE.*
