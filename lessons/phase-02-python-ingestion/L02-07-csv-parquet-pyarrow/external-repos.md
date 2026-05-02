# External repos — L02-07

## Core libraries
1. **[apache/arrow](https://github.com/apache/arrow)** — pyarrow source. Документация по типам и `pa.Schema`.
2. **[apache/parquet-format](https://github.com/apache/parquet-format)** — спека формата. Полезно понять row groups, column chunks, page структуру.
3. **[pola-rs/polars](https://github.com/pola-rs/polars)** — альтернативный DataFrame, нативно работает с Arrow и Parquet.

## Production use
4. **[duckdb/duckdb](https://github.com/duckdb/duckdb)** — пишет Parquet напрямую из SQL. В L00-03 уже видели, теперь понятен формат.
5. **[apache/iceberg-python](https://github.com/apache/iceberg-python)** — Iceberg на pyarrow.
6. **[delta-io/delta-rs](https://github.com/delta-io/delta-rs)** — Delta на pyarrow.

## Tooling
7. **[chhantyal/parquet-tools](https://github.com/chhantyal/parquet-tools)** — CLI для inspect Parquet (schema, stats, row groups).

## Дополнительно
- [Apache Arrow Python docs — Schema](https://arrow.apache.org/docs/python/data.html#schema)
- [Uber Engineering — Why Parquet](https://www.uber.com/blog/cost-efficiency-big-data/) — production reasoning.
