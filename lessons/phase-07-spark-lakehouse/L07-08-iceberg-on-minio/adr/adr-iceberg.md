# ADR — Iceberg для P6 Lakehouse Foundation

- **Дата:** 2026-04-28
- **Status:** Proposed
- **Контекст:** P6 Retail 360 lakehouse: bronze/silver/gold zone в MinIO (prod — S3). Daily ingest + occasional corrections старых записей + ad-hoc analytical queries из DuckDB/Athena. Срок хранения 3 года.

## Решение

Использовать **Apache Iceberg** как table format для silver и gold зон. Bronze остаётся plain Parquet (immutable, append-only).

## Альтернативы

| Опция | Pro | Con |
| --- | --- | --- |
| Plain Parquet (Hive partitions) | минимальная зависимость | нет ACID, race на overwrite, schema migrations болезненные |
| **Iceberg** (выбран) | hidden partitioning, MVCC, time travel, compaction one-SQL, multi-engine (Spark/Trino/Athena) | нужен catalog, чуть больше metadata I/O |
| Delta Lake | mature OSS + Databricks ecosystem, OPTIMIZE Z-ORDER | tightly bound к Databricks для advanced features, multi-engine хуже |
| Hudi | merge-on-read для streaming-CDC | сложнее операционно, fewer engines для ad-hoc queries |

## Последствия

**+** ACID + snapshot isolation для concurrent writers.
**+** Hidden partitioning избавляет от ошибок с partition column в WHERE.
**+** `MERGE INTO` для CDC pattern из Phase 08 streaming.
**+** Time travel для debug и audit.
**+** Multi-engine: Spark пишет, Athena/DuckDB читают (через Iceberg metadata).

**−** Нужен catalog: для дев — Hadoop catalog (file-based), для prod — Glue Catalog (Phase 09) или REST.
**−** `metadata/` директория растёт, нужен `expire_snapshots` cron.
**−** Не все engines (особенно старые версии) поддерживают Iceberg v2 spec.

## Решение по операционке

- Catalog: `hadoop` для local dev (`s3a://retail360/iceberg`), Glue для AWS (Phase 09).
- Compaction: ночной job `rewrite_data_files` на партициях за последние 7 дней.
- Snapshot expiration: `expire_snapshots` оставляет последние 30 дней.
- Migrations bronze → silver используют `MERGE INTO`.

## Когда пересмотреть

- Если перейдём на Databricks managed → пересмотреть в пользу Delta.
- Если single-engine стек (только Spark) → Delta дешевле в setup.
