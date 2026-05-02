# Exercise 01 — топ-10 клиентов по странам

1. CTE: `customer_rev` — суммарный revenue по клиенту и стране, исключая cancelled/returned.
2. CTE: `ranked` — добавляет rank через `row_number()`.
3. Финал: где `rk <= 10`.
4. Прогон в Postgres И в DuckDB.
5. Бонус: добавь `dense_rank()` и сравни — в каких странах разница (когда у нескольких клиентов одинаковый revenue).

## Чек

- [ ] 3+ CTE с именами-сущностями.
- [ ] PARTITION BY country, ORDER BY rev DESC.
- [ ] Понимаешь, в каких сценариях row_number даёт другой результат, чем dense_rank.
