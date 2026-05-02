# Exercise 02 — DuckDB читает Postgres напрямую

1. В DuckDB-сессии:
   ```sql
   INSTALL postgres;
   LOAD postgres;
   ATTACH 'host=localhost port=5432 dbname=retail360 user=retail360 password=retail360' AS pg (TYPE postgres);
   ```
2. Проверь:
   ```sql
   SELECT count(*) FROM pg.public.orders;
   SELECT * FROM pg.public.customers LIMIT 5;
   ```
3. Сделай join Postgres-таблицы с локальным Parquet:
   ```sql
   SELECT c.country, sum(o.amount_cents)/100.0 AS rev
   FROM pg.public.customers c
   JOIN read_parquet('data/orders/*.parquet') o USING (customer_id)
   GROUP BY 1 ORDER BY 2 DESC;
   ```

## Размышление

- Это «дешёвый CDC» для аналитики. Когда такой подход приемлем, а когда — нет? *Приемлем для ad-hoc и low-volume отчётов. Не подходит, если запросы создают нагрузку на OLTP — тогда нужен реальный CDC через WAL/Debezium.*
