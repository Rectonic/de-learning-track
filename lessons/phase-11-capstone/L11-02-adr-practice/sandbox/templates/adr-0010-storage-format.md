# ADR-0010: Apache Iceberg как table format для silver/gold zones

## Status
Accepted — 2026-04-28

## Context

В матрице L11-01 (req #5) выбираем формат для silver/gold zones lakehouse. Constraints и requirements:
- **F6** Schema evolution friendly: source может drop/rename columns.
- **F7** GDPR right-to-erasure: delete by user_id < 30 дней.
- **NFR4** Volume 3TB/мес, growing 30%/год.
- **NFR7** Retention hot 90 дней, cold 7 лет.
- **C2** AWS-only.
- **C7** Команда знает Spark + SQL, не имеет глубокой Databricks expertise.

Raw zone остаётся CSV/JSON parquet (`Iceberg overhead не нужен на immutable bronze`). Это решение касается только silver/gold (transformed zones).

Текущий проект использует Parquet partitioned by date. Без table format не можем делать DELETE для GDPR без full rewrite партиции, schema-changes на уже записанных файлах требуют ручного `ALTER`.

## Decision

Используем **Apache Iceberg V2** как table format для silver/gold zones.
- Catalog: AWS Glue Data Catalog (vendor-neutral spec, AWS-managed для simplicity).
- Storage: S3.
- Engines: Spark (write), Athena (read).
- Snapshot retention: 7 дней (балланс между recovery и storage cost).

## Consequences

### Positive
- **GDPR DELETE** работает в transactions через `DELETE FROM table WHERE user_id = ?`.
- **Schema evolution** atomic: add/drop/rename column не требует rewrite файлов.
- **Time travel** для audit и debug ("показать таблицу как было вчера").
- **Hidden partitioning** — query writer не указывает partition column, Iceberg сам распределяет.
- **Multi-engine compat**: Athena и Spark читают одну таблицу без миграции.
- **Vendor neutral** — не привязаны к Databricks runtime.

### Negative (acceptable)
- **Op complexity**: компактация small files и snapshot expiration требуют maintenance jobs.
- **Storage cost overhead**: snapshots увеличивают storage ~10–15% при 7-day retention.
- **Команда warmup**: Iceberg-specific concepts (catalog, snapshots, manifest files) — 1-2 недели погружения.
- **Athena CTAS на Iceberg** имеет ограничения versus Hive tables (некоторые DDL features missing).

### Neutral
- **Latest Spark/Athena versions required**: Iceberg 1.5+ требует Spark 3.4+, Athena Engine v3.

## Alternatives considered

### Delta Lake (rejected)
- Production-grade, особенно с Databricks runtime, лучшая perf на streaming workloads.
- **Rejected because:** наша compute = AWS-native (Athena, EMR Serverless), Delta best perf требует Databricks photon. Vendor lock на Databricks противоречит C2 (AWS-only commitment) и cost ceiling. Open source Delta работает на Spark, но Athena Engine 3 для Delta — preview-уровень в 2026Q1.

### Apache Hudi (rejected)
- Также supports DELETE, MERGE, time travel.
- **Rejected because:** более сложный для streaming setup, COW vs MOR confusion для нашего batch-heavy workload, экосистема поменьше Iceberg на 2026 (опрос Confluent + survey AWS users).

### Parquet only + custom schema management (rejected)
- Currently in use, минимальная op overhead.
- **Rejected because:** не поддерживает DELETE без full partition rewrite (F7 GDPR delete < 30 дней не реализуем cost-effectively на 3TB), schema evolution требует custom code (F6).

## Trigger to revisit

Пересмотреть если:
- **Операционная**: Iceberg op overhead превысит 10 dev hours/мес в течение 3 мес подряд (compactions, debugs).
- **Cost**: Iceberg storage overhead > 25% baseline parquet в течение 2 мес.
- **Vendor shift**: команда переходит на Databricks runtime для batch (тогда Delta natively).
- **Volume**: > 50TB cumulative размер lakehouse (Iceberg metadata начинает быть bottleneck — ревью compaction strategy).

## Verification

| Metric | Target | Source | Frequency |
|---|---|---|---|
| GDPR DELETE end-to-end | < 1h для 1M user_id batch | Spark job duration | per quarter test |
| Schema evolution downtime | 0 минут | dbt run logs | per change |
| Storage overhead vs parquet | < 15% | S3 metrics + query | monthly |
| Compaction job duration | < 30 min для 1TB partition | EMR Serverless logs | weekly |
| Athena query perf на Iceberg | p95 < 30s vs Parquet p95 | Athena workgroup metrics | weekly |

## References

- L11-01 architecture-matrix #5
- F6, F7, NFR4 in `requirements.md`
- [Apache Iceberg docs](https://iceberg.apache.org/)
- [AWS Iceberg on S3 best practices](https://docs.aws.amazon.com/athena/latest/ug/querying-iceberg.html)
