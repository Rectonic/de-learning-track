# Project Catalog

Проекты идут по принципу "один сквозной продукт, растущая сложность". Каждый проект должен закончиться runnable artifact, README, tests или checks, коротким design note и review.

## P0. Engineering baseline для аналитика

### Закрепляет

Git, terminal, Python environment, SQL sandbox, pytest, reproducibility, README.

### Вход

Грязные CSV: orders, customers, payments, products.

### Выход

CLI или script pipeline:

CSV -> raw table/files -> cleaned table -> simple mart.

### Acceptance criteria

- `make setup`, `make test`, `make run` или аналог работают.
- Есть smoke test.
- README описывает setup, run, data, troubleshooting.
- Нет secrets и absolute local paths.

### Labs

- Починить flaky test.
- Найти hardcoded path.
- Исправить broken environment variable.
- Провести review плохого README.

### Portfolio artifact

Repo template для всех следующих проектов.

## P1. Analytical DWH на Postgres/DuckDB

### Закрепляет

Advanced SQL, window functions, CTE discipline, star schema, grain, EXPLAIN, indexes.

### Вход

Retail source tables.

### Выход

Facts, dimensions, marts:

- daily revenue;
- cohort retention;
- refund rate;
- product performance;
- customer LTV draft;
- inventory risk.

### Acceptance criteria

- 15 business questions answered with SQL.
- Grain documented for every mart.
- Constraints или tests for keys/nulls.
- 3 slow queries have `EXPLAIN before/after`.
- Metric definitions documented.

### Labs

- Dedup with window functions.
- Gaps and islands.
- Cohort retention.
- SCD2 customer dimension.
- Index selection under workload.

### Portfolio artifact

SQL case study: "From raw retail data to BI-ready marts".

## P2. Batch ingestion framework

### Закрепляет

Python ingestion, API clients, pagination, retries, idempotency, raw immutable zone, manifests.

### Вход

REST API, CSV drops, optional public data source.

### Выход

Ingestion CLI:

source -> raw files -> manifest -> normalized load.

### Acceptance criteria

- Retry/backoff for transient failures.
- Timeout set explicitly.
- Manifest has run_id, source, checksum, row_count, extracted_at.
- Rerun does not duplicate.
- Unit and integration tests exist.

### Labs

- API returns 429.
- API returns duplicate page.
- Partial download.
- Schema adds a new column.
- Bad record quarantine.

### Portfolio artifact

Reusable ingestion package with reliability notes.

## P3. dbt analytics warehouse

### Закрепляет

dbt sources, staging, marts, tests, docs, snapshots, incremental models, lineage.

### Вход

Raw/silver tables from P2.

### Выход

dbt project:

sources -> staging -> intermediate -> marts.

### Acceptance criteria

- `dbt build` passes.
- Sources documented.
- Freshness checks configured where relevant.
- Generic and custom tests exist.
- Docs generated.
- At least one snapshot.
- At least one incremental model with full-refresh strategy.

### Labs

- Broken source freshness.
- Incremental duplicates.
- Relationship test fails.
- Custom test for revenue non-negative.
- Lineage investigation.

### Portfolio artifact

dbt docs screenshots/site and metric catalog.

## P4. Orchestration pipeline

### Закрепляет

Airflow/Dagster, scheduling, retries, sensors, backfills, logging, runbook.

### Вход

P2 ingestion + P3 dbt project.

### Выход

Scheduled pipeline:

ingest -> validate -> transform -> publish -> notify.

### Acceptance criteria

- Backfill for 30 days works.
- Retry does not duplicate data.
- Failed task has recovery steps.
- Logs are useful.
- Business logic is not hidden inside DAG file.

### Labs

- DAG fails halfway.
- Sensor waits for missing file.
- Retry creates duplicate unless fixed.
- Backfill window wrong by one day.
- SLA miss notification.

### Portfolio artifact

DAG/assets repo section plus operational runbook.

## P5. Data quality and contracts

### Закрепляет

dbt tests, Great Expectations/Soda style checks, contracts, bad records, severity, ownership.

### Вход

Known dirty datasets and changing schemas.

### Выход

Quality gates before publish.

### Acceptance criteria

- Checks cover freshness, completeness, uniqueness, accepted values, referential integrity.
- Bad records are quarantined or rejected intentionally.
- Severity levels defined.
- Owner and remediation steps documented.
- Breaking schema change has contract decision.

### Labs

- Null spike.
- Duplicate keys.
- Broken foreign key.
- Late file.
- Unexpected enum value.

### Portfolio artifact

Data quality report and data contract examples.

## P6. Data lake / lakehouse foundation

### Закрепляет

Object storage, Parquet, partitioning, compression, bronze/silver/gold, schema evolution.

### Вход

Raw files and event data.

### Выход

MinIO/S3-compatible lake:

raw -> bronze Parquet -> silver normalized -> gold aggregates.

### Acceptance criteria

- Partition strategy documented.
- CSV vs Parquet benchmark included.
- Schema evolution scenario tested.
- High-cardinality partition mistake explained.
- Table layout readable by DuckDB/Spark.

### Labs

- Small files cleanup.
- Partition pruning.
- Compression comparison.
- Schema drift recovery.

### Portfolio artifact

Lake architecture ADR.

## P7. Spark batch processing

### Закрепляет

PySpark, DataFrames, Spark SQL, joins, shuffles, skew, partitioning, performance notes.

### Вход

10-100M synthetic rows or larger public dataset.

### Выход

Spark jobs for enrichment and aggregates.

### Acceptance criteria

- Job runs locally/containerized.
- Tests exist for transformations.
- `explain` analyzed.
- Skew mitigation or broadcast strategy documented.
- Runtime/cost notes included.

### Labs

- Broadcast join.
- Salting skewed keys.
- Repartition vs coalesce.
- Avoiding `collect`.
- Small files compaction.

### Portfolio artifact

Spark performance case study.

## P8. Kafka streaming pipeline

### Закрепляет

Topics, partitions, consumer groups, offsets, event schema, late/duplicate events, DLQ, lag monitoring.

### Вход

Retail event generator: page views, carts, checkouts, payments.

### Выход

Kafka -> consumer/Spark Structured Streaming -> serving table.

### Acceptance criteria

- Restart does not lose processing state.
- Duplicate events handled.
- Late events handled according to policy.
- Poison messages go to DLQ.
- Consumer lag/freshness visible.

### Labs

- Replay from offset.
- Bad partition key.
- Consumer lag incident.
- Event schema version bump.
- Late event changes daily metric.

### Portfolio artifact

Streaming demo with incident notes.

## P9. CDC and incremental processing

### Закрепляет

CDC, offsets, deletes, SCD, audit reconciliation, replay.

### Вход

OLTP Postgres source with inserts/updates/deletes.

### Выход

Current and history tables in warehouse/lake.

### Acceptance criteria

- Inserts, updates and deletes reconcile with source.
- Replay from offset works.
- Audit counts exist.
- Out-of-order updates handled or explicitly rejected.
- Delete propagation policy documented.

### Labs

- Delete propagation bug.
- Out-of-order update.
- Schema drift in CDC stream.
- Replay duplicates without idempotency.

### Portfolio artifact

CDC design note.

## P10. Data product / serving layer

### Закрепляет

Metrics, semantic definitions, BI-ready marts, API/dashboard, stakeholder communication.

### Вход

Curated marts and streaming aggregates.

### Выход

Retail 360 data product:

- metric catalog;
- dashboard or API;
- stakeholder docs;
- reconciliation report.

### Acceptance criteria

- Metrics have owner, definition, grain and exclusions.
- Dashboard numbers reconcile with warehouse.
- Latency and freshness stated.
- Data consumers know how to use tables.

### Labs

- Finance vs Product metric mismatch.
- Dashboard regression.
- Late data changes KPI.
- Cache/staleness scenario.

### Portfolio artifact

Published data product case.

## P11. Observability, lineage, incidents

### Закрепляет

Freshness, volume, logs, metrics, lineage, SLO, runbooks, postmortems.

### Вход

Running pipelines from previous projects.

### Выход

Monitoring and incident response layer.

### Acceptance criteria

- Alerts are actionable.
- Freshness/volume/failure dashboard exists.
- Lineage graph or lineage documentation exists.
- At least one incident simulation and postmortem.
- Runbook explains recovery and escalation.

### Labs

- Silent data delay.
- Null spike.
- Failed backfill.
- Alert fatigue cleanup.
- Root cause from logs.

### Portfolio artifact

On-call runbook and postmortem.

## P12. Cloud, IaC, CI/CD, security

### Закрепляет

Terraform, cloud storage, warehouse, IAM, secrets, CI/CD, backups, cost.

### Вход

Local data platform.

### Выход

Minimal cloud/dev deployment.

### Acceptance criteria

- Terraform creates required resources.
- CI validates infrastructure and app changes.
- Secrets are not stored in repo.
- Least privilege policy documented.
- Backup/restore or destroy/recreate path tested.
- Cost estimate exists.

### Labs

- Bad IAM policy review.
- Terraform drift.
- Broken deploy.
- Secret leak prevention.
- Cost budget exceeded scenario.

### Portfolio artifact

Deployment repo section and infrastructure ADR.

## P13. Capstone: production DE platform

### Закрепляет

End-to-end Data Engineering: batch, streaming, quality, orchestration, cloud, observability, system design.

### Вход

Retail 360 source systems:

- OLTP database;
- REST API;
- CSV/file drops;
- event stream.

### Выход

Portfolio-grade platform:

source systems -> ingestion -> lake/warehouse -> dbt -> quality -> orchestration -> observability -> data product.

### Acceptance criteria

- Bootstrap path works.
- Tests pass.
- CI green.
- Backfill works.
- Data quality gates exist.
- Streaming pipeline handles duplicates/late events.
- Monitoring and runbook exist.
- Architecture ADRs explain trade-offs.
- 10-minute demo and 30-minute design defense prepared.

### Labs

- Full incident simulation.
- Cost review.
- Security review.
- Backfill/replay drill.
- Stakeholder asks for real-time; decide if justified.

### Portfolio artifact

Final case study: README, architecture, demo, screenshots, ADRs, tests, runbook, review notes.

