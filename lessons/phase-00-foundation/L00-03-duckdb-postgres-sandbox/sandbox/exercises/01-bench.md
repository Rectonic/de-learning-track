# Exercise 01 — bench Postgres vs DuckDB

1. `make seed-full` — сгенерит 1M orders.
2. Запусти один и тот же запрос в обеих БД:
   ```sql
   SELECT date_trunc('month', order_ts) AS m, sum(amount_cents)/100.0 AS rev
   FROM orders GROUP BY 1 ORDER BY 1;
   ```
3. Замерь:
   - Postgres: `\timing on` перед запросом.
   - DuckDB: `.timer on`.
4. Запиши в `notes.md`:
   - Время Postgres (cold), Postgres (warm), DuckDB (cold).
   - Гипотеза: почему DuckDB быстрее? Колонковое чтение или меньше работы по MVCC?
5. Создай индекс в Postgres `CREATE INDEX ON orders (date_trunc('month', order_ts));` — стало быстрее? **Это вообще валидный индекс?** (подсказка: read PostgreSQL docs про expression indexes).

## Размышление

- Что бы ты ответил аналитику, который требует «ускорь Postgres до DuckDB»? *Скорее всего — это OLAP-нагрузка, и место ей не в OLTP. Покажи цифры, предложи зеркало в Parquet.*
