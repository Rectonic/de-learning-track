# External repos — L02-09

## Schema/contract tooling
1. **[python-jsonschema/jsonschema](https://github.com/python-jsonschema/jsonschema)** — JSON Schema validation для Python.
2. **[apache/avro](https://github.com/apache/avro)** — Avro schema evolution rules: компатибельность forward/backward.
3. **[confluentinc/schema-registry](https://github.com/confluentinc/schema-registry)** — production-grade schema registry для Kafka.
4. **[bufbuild/buf](https://github.com/bufbuild/buf)** — protobuf, но философия `buf breaking` — образец как считать breaking change.

## DE production
5. **[dbt-labs/dbt-core — sources schema YAML](https://github.com/dbt-labs/dbt-core)** — посмотри как dbt описывает source schemas.
6. **[great-expectations/great_expectations](https://github.com/great-expectations/great_expectations)** — `expect_table_columns_to_match_ordered_list` — близкий паттерн.

## Дополнительно
- [Confluent — Schema Evolution and Compatibility](https://docs.confluent.io/platform/current/schema-registry/avro.html) — backward/forward/full.
- [Martin Kleppmann — Designing Data-Intensive Applications, Ch 4](https://dataintensive.net/) — schema evolution в depth.
