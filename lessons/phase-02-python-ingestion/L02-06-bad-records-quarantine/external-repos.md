# External repos — L02-06

## Validation libraries
1. **[pydantic/pydantic](https://github.com/pydantic/pydantic)** — v2 — самый популярный type-driven validator. **Default-выбор.**
2. **[python-jsonschema/jsonschema](https://github.com/python-jsonschema/jsonschema)** — JSON Schema spec, для cross-language контрактов.
3. **[great-expectations/great_expectations](https://github.com/great-expectations/great_expectations)** — heavyweight DQ framework (детально в L10).

## Production patterns
4. **[apache/airflow — providers/common/io](https://github.com/apache/airflow/tree/main/providers/src/airflow/providers/common/io)** — file-system patterns.
5. **[dlthub/dlt](https://github.com/dlt-hub/dlt)** — declarative ingestion, посмотри как они трактуют schema evolution и invalid records.

## Quarantine examples (publicly readable)
6. **[mozilla/bigquery-etl](https://github.com/mozilla/bigquery-etl)** — публичный production ETL, schema-validation patterns.

## Дополнительно
- [Pydantic v2 docs — ValidationError](https://docs.pydantic.dev/latest/usage/exceptions/) — структура.
- [Martin Fowler — Tolerant Reader](https://martinfowler.com/bliki/TolerantReader.html) — почему пропускать unknown поля > падать.
