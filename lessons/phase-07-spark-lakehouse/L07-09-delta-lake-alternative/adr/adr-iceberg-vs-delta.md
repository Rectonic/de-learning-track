# ADR — Iceberg vs Delta для P6 Lakehouse

- **Дата:** 2026-04-28
- **Status:** Decided
- **Контекст:** P6 lakehouse будет жить на AWS (S3 + Glue Catalog). Engines: Spark (EMR Serverless), Athena (для аналитиков), Trino-эксперимент в будущем, dbt поверх Spark. CDC из Phase 08 streaming. Multi-tenant Retail 360.

## Решение

**Iceberg.** Delta остаётся как опция для отдельных сценариев (если кто-то поднимет Databricks workspace).

## Аргументация по 5 критериям

| Критерий | Iceberg | Delta | Какой важен | Победитель |
| --- | --- | --- | --- | --- |
| Catalog | Glue / REST nativ | path-based / Unity | Glue является primary AWS catalog | Iceberg |
| Multi-engine | Spark + Athena + Trino + DuckDB | Spark first | Athena native чтение critical | Iceberg |
| OPTIMIZE | rewrite_data_files (binpack/sort) | OPTIMIZE + ZORDER | оба норм | tie |
| CDC / Change feed | `incremental_changes` (новое) | Change Data Feed (mature) | важно для P9 CDC | Delta |
| Vendor neutrality | Apache Foundation | Linux Foundation, drive Databricks | хотим vendor-neutral | Iceberg |

Iceberg выигрывает по 3 критериям, Delta по 1, один tie. Решающее: AWS Athena native + Glue + multi-engine.

## Последствия

**+** Athena читает таблицы без manifest workaround.
**+** Glue Catalog хранит metadata, не нужно поднимать REST catalog в prod.
**+** Multi-engine ready: Trino-эксперимент в будущем без миграции данных.
**−** CDC через Iceberg `incremental_changes` менее зрелый — придётся компенсировать в P8/P9 (вручную хранить change tables, или Debezium → Iceberg).

## План миграции на Iceberg (если уже есть plain Parquet)

1. `CALL system.migrate_table('hive.retail.orders')` — in-place миграция Hive → Iceberg.
2. Verify metadata через `SELECT * FROM ... .history`.
3. Read-validation: сравни row counts через старые Athena queries.
4. Постепенно подменить INSERT job'ы на `MERGE INTO`.

## Когда пересмотреть

- Если организация мигрирует на Databricks → пересмотреть в пользу Delta + Unity Catalog.
- Если CDC pipeline критично нужен сегодня и Iceberg incremental_changes не справится → Delta для CDC tables.

## Связь с другими ADR

- ADR-0006 (L07-08): Iceberg как table format в principle.
- Этот ADR-0007: подтверждает выбор после сравнения с Delta.
