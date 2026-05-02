# External repos — L01-01

1. **[mattm/sql-style-guide](https://github.com/mattm/sql-style-guide)** — стиль-гайд по SQL, основанный на CTE-first философии. Что украсть: правила именования, форматирование, какой случай использовать lower vs UPPER.
2. **[treffynnon/sqlstyle.guide](https://github.com/treffynnon/sqlstyle.guide)** — альтернативный гайд (тот, что цитируют GitLab Data team). Сравни две философии.
3. **[gitlab-data/analytics](https://gitlab.com/gitlab-data/analytics)** — public DE-monorepo GitLab. Открой `transform/snowflake-dbt/models/` — увидишь CTE-стиль production-уровня.
4. **[dbt-labs/jaffle_shop](https://github.com/dbt-labs/jaffle_shop)** — модели в `models/marts/` показывают каноничный stg → int → mart pattern, реализованный через CTE.
5. **[lukasmasuch/best-of-sql](https://github.com/ml-tooling/best-of-sql)** — куратор инструментов работы с SQL, включая форматтеры (sqlfluff, sql-formatter).
