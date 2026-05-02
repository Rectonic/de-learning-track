# External repos — L00-03

Каждое репо — 30–60 минут чтения исходника, не просто README.

1. **[dbt-labs/jaffle-shop-classic-duckdb](https://github.com/dbt-labs/jaffle-shop-classic-duckdb)** — каноничный jaffle_shop, переписанный под DuckDB. Покажет, как в production-проекте dbt инициализируется DuckDB-профиль и где живёт seed-data. Что искать: `profiles.yml`, `dbt_project.yml`, способ прокидки `path` для DuckDB-файла.
2. **[duckdb/duckdb_web](https://github.com/duckdb/duckdb_web)** — официальная документация. Полезные разделы: `data/parquet`, `extensions/httpfs`, `guides/python`. Как читать: ходи по «Documentation → Guides → Importing Data» и копируй сниппеты в свой DuckDB-CLI.
3. **[postgres/postgres](https://github.com/postgres/postgres)** — мирор репо самого Postgres. **Не** для чтения целиком. Полезный артефакт: `src/backend/access/heap/README.HOT` (как работает MVCC и HOT updates) — 15 минут чтения, и ты понимаешь, почему «удалённая» строка живёт ещё какое-то время.
4. **[awesome-postgres](https://github.com/dhamaniasad/awesome-postgres)** — кураторский каталог расширений и инструментов. Зайди и сохрани в закладки `pgcli`, `pgloader`, `pg_stat_statements` — пригодятся в Phase 01.
5. **[duckdb/duckdb-postgres](https://github.com/duckdb/duckdb-postgres)** — расширение `postgres_scanner`: DuckDB читает Postgres напрямую как table function. Это «дешёвый CDC» для аналитики. Что попробовать: `INSTALL postgres; LOAD postgres; ATTACH 'host=... dbname=retail360' AS pg (TYPE postgres);` — потом `SELECT * FROM pg.public.orders;`.
