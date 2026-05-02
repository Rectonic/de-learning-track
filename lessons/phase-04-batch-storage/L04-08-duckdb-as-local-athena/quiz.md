# Quiz — L04-08 DuckDB as local Athena

> Confidence до: __ / 5

> [!question] 1. DuckDB httpfs — что даёт?
> [!success]- Ответ
> Extension для чтения файлов из S3-compatible storage (S3, MinIO, GCS, R2). Работает по https/http с auth. `INSTALL httpfs; LOAD httpfs`.

> [!question] 2. DuckDB vs Athena — главные сходства?
> [!success]- Ответ
> Оба — analytical SQL engine для Parquet on object storage. Hive partitioning, predicate pushdown, parallel scans. SQL почти identical.

> [!question] 3. DuckDB vs Athena — главные различия?
> [!success]- Ответ
> Athena: Glue catalog (table mappings), serverless cost-per-scan, AWS-only. DuckDB: explicit file paths, embedded local, free, multi-cloud.

> [!question] 4. MinIO setup в DuckDB?
> [!success]- Ответ
> SET s3_endpoint='localhost:9000', s3_access_key_id, s3_secret_access_key, s3_use_ssl=false, s3_url_style='path'.

> [!question] 5. Use case: cheap Athena prototyping?
> [!success]- Ответ
> Скопируй 1 partition в local MinIO. DuckDB query тот же. Iterate без cost. Финальный запрос — в Athena.

> [!question] 6. dbt-duckdb для local dev?
> [!success]- Ответ
> Adapter позволяет dbt run локально на DuckDB → MinIO Parquet. Production target — Athena/Snowflake. Same models, fast iteration.

> Confidence после: __ / 5
