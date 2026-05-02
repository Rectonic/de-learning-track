# External repos — L01-09

## Dedup в production pipelines

1. **[dbt-labs/dbt-utils — `deduplicate` macro](https://github.com/dbt-labs/dbt-utils/blob/main/macros/sql/deduplicate.sql)** — каноничный dedup-макрос, который оборачивает паттерн ROW_NUMBER + tiebreaker. Источник истины: как dbt сообщество это решает.

2. **[dbt-labs/jaffle_shop](https://github.com/dbt-labs/jaffle_shop)** — пример простого pipeline; полезно увидеть, где именно стоит dedup и почему staging — правильное место.

## Snapshot/SCD2 как развитие dedup

3. **[dbt-labs/dbt-core — snapshots docs source](https://github.com/dbt-labs/docs.getdbt.com/blob/current/website/docs/docs/build/snapshots.md)** — связано с [[L01-06-scd2-by-hand]]; показывает, как dedup превращается в SCD2 при time-tracking.

## Schema and data contracts

4. **[atlassian/data-contract-template](https://github.com/atlassian/data-contract-template)** — пример формата data contract'а. Полезно как референс для записи tiebreaker rules в `docs/data-contracts/`.

## Дополнительное чтение

- [dbt deduplicate macro changelog](https://github.com/dbt-labs/dbt-utils/blob/main/CHANGELOG.md) — следи, как evolves сам паттерн.
- [Snowflake QUALIFY clause](https://docs.snowflake.com/en/sql-reference/constructs/qualify).
