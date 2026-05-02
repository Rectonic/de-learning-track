# External repos — L02-08

## CLI libraries
1. **[tiangolo/typer](https://github.com/tiangolo/typer)** — официальная документация, examples.
2. **[pallets/click](https://github.com/pallets/click)** — основа typer; почитать, чтобы понимать что под капотом.
3. **[Textualize/rich](https://github.com/Textualize/rich)** — typer интегрируется с rich для красивого вывода.

## Production CLI
4. **[apache/airflow — airflow CLI](https://github.com/apache/airflow/tree/main/airflow/cli)** — большой scale CLI на argparse, посмотри structure.
5. **[dbt-labs/dbt-core — cli](https://github.com/dbt-labs/dbt-core/tree/main/core/dbt/cli)** — `dbt run`, `dbt test` — образец domain-specific CLI на click.
6. **[Snowflake-Labs/snowcli](https://github.com/Snowflake-Labs/snowflake-cli)** — production typer-app.

## Дополнительно
- [Heroku — 12-factor — Logs/Config](https://12factor.net/) — пересечение с CLI design.
- [Click docs — testing](https://click.palletsprojects.com/en/stable/testing/).
