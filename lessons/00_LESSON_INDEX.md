# Lesson Index

> [!tip] Установи плагин Dataview
> Settings → Community plugins → Browse → Dataview → Install → Enable. Без него таблицы ниже останутся текстом — тогда используй `python scripts/build_index.py`.

## По фазам (главная навигация)

```dataview
TABLE
  duration_hours AS "h",
  project AS "Project",
  status AS "Status"
FROM "lessons"
WHERE lesson_code
SORT lesson_code ASC
GROUP BY phase
```

## По проекту

```dataview
TABLE
  lesson_code,
  title,
  duration_hours AS "h",
  status
FROM "lessons"
WHERE project
SORT project, lesson_code
GROUP BY project
```

## Что не пройдено

```dataview
TABLE
  lesson_code,
  title,
  phase,
  duration_hours AS "h"
FROM "lessons"
WHERE status != "completed" AND lesson_code
SORT phase ASC, order ASC
```

## Короткие уроки (≤ 1.5 часа)

```dataview
TABLE
  lesson_code,
  title,
  duration_hours AS "h",
  phase
FROM "lessons"
WHERE status != "completed" AND duration_hours <= 1.5
SORT duration_hours ASC
```

## Все Spark-уроки

```dataview
LIST
FROM "lessons"
WHERE contains(tags, "spark")
SORT lesson_code ASC
```

## Все dbt-уроки

```dataview
LIST
FROM "lessons"
WHERE contains(tags, "dbt")
SORT lesson_code ASC
```

## Stale: давно не reviewed (> 60 дней)

```dataview
TABLE
  last_reviewed,
  lesson_code,
  title
FROM "lessons"
WHERE status = "completed" AND date(today) - date(last_reviewed) > dur(60 days)
SORT last_reviewed ASC
```

## Список всех уроков (на случай отсутствия Dataview)

### Phase 00 — Foundation
- [[L00-01-git-as-engineering-tool|L00-01 Git как инженерный инструмент]] · 1.5 h · P0
- [[L00-02-python-env-and-pytest|L00-02 Python venv + pytest]] · 2 h · P0
- [[L00-03-duckdb-postgres-sandbox|L00-03 DuckDB и Postgres локально]] · 2 h · P0
- [[L00-04-makefile-justfile-discipline|L00-04 Makefile дисциплина]] · 1 h · P0
- [[L00-05-readme-as-contract|L00-05 README как контракт]] · 1 h · P0
- [[L00-06-secrets-and-config-hygiene|L00-06 Secrets и .env гигиена]] · 1 h · P0
- [[L00-07-ai-code-review-loop|L00-07 AI code review loop]] · 1.5 h · P0

### Phase 01 — Advanced SQL & Modeling
- [[L01-01-cte-and-readable-sql|L01-01 CTE и читаемость]] · 1.5 h · P1
- [[L01-02-window-functions-ranking|L01-02 Window functions: ranking]] · 2 h · P1
- [[L01-03-window-functions-running-totals|L01-03 Window functions: lag/lead]] · 2 h · P1
- [[L01-04-gaps-and-islands|L01-04 Gaps and islands]] · 1.5 h · P1
- [[L01-05-kimball-grain-facts-dims|L01-05 Grain, facts, dimensions]] · 2.5 h · P1
- [[L01-06-scd2-by-hand|L01-06 SCD2 руками на SQL]] · 2 h · P1
- [[L01-07-explain-and-query-plan|L01-07 EXPLAIN и query plan]] · 2 h · P1
- [[L01-08-indexes-btree-partial-composite|L01-08 Индексы]] · 2 h · P1
- [[L01-09-dedup-patterns|L01-09 Dedup паттерны]] · 1.5 h · P1
- [[L01-10-sql-mystery-revenue-mismatch|L01-10 SQL mystery: revenue]] · 2 h · P1

### Phase 02 — Python для DE
- [[L02-01-typing-pathlib-logging|L02-01 typing, pathlib, logging baseline]] · 1.5 h · P2
- [[L02-02-idempotency-and-manifest|L02-02 Idempotency и manifest]] · 2 h · P2
- [[L02-03-api-client-pagination-retries|L02-03 API client: pagination, retries]] · 2.5 h · P2
- [[L02-04-structured-exceptions-retry-policy|L02-04 Structured exceptions и retry]] · 1.5 h · P2
- [[L02-05-tests-unit-integration-fixtures|L02-05 Tests: unit, integration, fixtures]] · 2 h · P2
- [[L02-06-bad-records-quarantine|L02-06 Bad records и quarantine]] · 2 h · P2
- [[L02-07-csv-parquet-pyarrow|L02-07 CSV/Parquet IO с pyarrow]] · 1.5 h · P2
- [[L02-08-cli-typer|L02-08 CLI с typer]] · 1.5 h · P2
- [[L02-09-schema-drift-detection|L02-09 Schema drift detection]] · 2 h · P2
- [[L02-10-synthetic-data-generator|L02-10 Synthetic data generator]] · 2 h · P2

### Phase 03 — Docker, Git, CI
- [[L03-01-dockerfile-best-practices|L03-01 Dockerfile best practices]] · 2 h · P12
- [[L03-02-docker-compose-app-postgres-minio|L03-02 Docker Compose: app + Postgres + MinIO]] · 2 h · P12
- [[L03-03-volumes-networks-ephemeral|L03-03 Volumes, networks, ephemeral state]] · 1.5 h · P12
- [[L03-04-github-actions-lint-test|L03-04 GitHub Actions: lint + test]] · 2 h · P12
- [[L03-05-github-actions-build-push|L03-05 GitHub Actions: build + push GHCR]] · 1.5 h · P12
- [[L03-06-pre-commit-hooks|L03-06 Pre-commit hooks]] · 1 h · P12
- [[L03-07-conventional-commits-changelog|L03-07 Conventional commits + changelog]] · 1 h · P12
- [[L03-08-secrets-image-scanning|L03-08 Secrets и image scanning]] · 1.5 h · P12

### Phase 04 — Batch ingestion & storage
- [[L04-01-raw-immutable-zone-manifest|L04-01 Raw immutable zone и manifest]] · 1.5 h · P6
- [[L04-02-csv-parquet-orc-benchmark|L04-02 CSV vs Parquet vs ORC]] · 2 h · P6
- [[L04-03-compression-snappy-zstd-gzip|L04-03 Compression: snappy, zstd, gzip]] · 1 h · P6
- [[L04-04-partitioning-by-date|L04-04 Partitioning by date]] · 2 h · P6
- [[L04-05-anti-pattern-high-cardinality-partition|L04-05 Anti-pattern: high-cardinality partition]] · 1.5 h · P6
- [[L04-06-backfill-window-idempotent-overwrite|L04-06 Backfill window и idempotent overwrite]] · 2 h · P6
- [[L04-07-schema-evolution-parquet|L04-07 Schema drift recovery в Parquet]] · 2 h · P6
- [[L04-08-duckdb-as-local-athena|L04-08 DuckDB как local Athena]] · 1.5 h · P6

### Phase 05 — dbt analytics engineering
- [[L05-01-dbt-init-sources-staging|L05-01 dbt init — sources, staging, ref()]] · 2 h · P3
- [[L05-02-dbt-tests-docs-freshness|L05-02 dbt tests, docs, freshness]] · 2 h · P3
- [[L05-03-incremental-models|L05-03 Incremental models]] · 2.5 h · P3
- [[L05-04-snapshots-and-scd2|L05-04 Snapshots и SCD2]] · 2 h · P3
- [[L05-05-macros-without-abuse|L05-05 Macros без злоупотреблений]] · 1.5 h · P3
- [[L05-06-custom-tests|L05-06 Custom singular и generic tests]] · 2 h · P3
- [[L05-07-seeds-and-reference-data|L05-07 Seeds и reference data]] · 1 h · P3
- [[L05-08-exposures-semantic-layer|L05-08 Exposures, semantic layer]] · 1.5 h · P3
- [[L05-09-dbt-ci-slim|L05-09 dbt в CI — slim CI]] · 2 h · P3
- [[L05-10-lineage-investigation|L05-10 Lineage investigation lab]] · 1.5 h · P3

### Phase 06 — Orchestration
- [[L06-01-airflow-astro-first-dag|L06-01 Airflow Astro CLI — первый DAG]] · 2 h · P4
- [[L06-02-taskflow-api|L06-02 TaskFlow API и dependencies]] · 1.5 h · P4
- [[L06-03-sensors-dataset-triggers|L06-03 Sensors и dataset triggers]] · 1.5 h · P4
- [[L06-04-idempotent-retries-xcom|L06-04 Idempotent retries и XCom]] · 2 h · P4
- [[L06-05-backfill-30-days|L06-05 Backfill 30 дней с recovery]] · 2 h · P4
- [[L06-06-cosmos-dbt-in-airflow|L06-06 Cosmos — dbt в Airflow]] · 2 h · P4
- [[L06-07-dagster-assets|L06-07 Dagster — assets parallel session]] · 2 h · P4
- [[L06-08-incident-dag-mid-failure|L06-08 Incident drill — DAG падает]] · 2 h · P4

### Phase 07 — Spark & lakehouse
- [[L07-01-pyspark-dataframe-baseline|L07-01 PySpark DataFrame baseline]] · 2 h · P7
- [[L07-02-spark-explain-plans|L07-02 Spark explain plans]] · 1.5 h · P7
- [[L07-03-joins-shuffle-broadcast-sortmerge|L07-03 Spark joins]] · 2 h · P7
- [[L07-04-skew-detection-salting|L07-04 Skew — detection и salting]] · 2 h · P7
- [[L07-05-repartition-vs-coalesce|L07-05 Repartition vs coalesce]] · 1.5 h · P7
- [[L07-06-partition-pruning-lab|L07-06 Partition pruning lab]] · 2 h · P7
- [[L07-07-small-files-compaction|L07-07 Small files compaction]] · 1.5 h · P7
- [[L07-08-iceberg-on-minio|L07-08 Iceberg на MinIO с Spark]] · 2.5 h · P6
- [[L07-09-delta-lake-alternative|L07-09 Delta Lake — альтернатива]] · 2 h · P6
- [[L07-10-spark-vs-duckdb|L07-10 Spark vs DuckDB]] · 1.5 h · P7

### Phase 08 — Kafka & streaming
- [[L08-01-kafka-kraft-local|L08-01 Kafka в KRaft-режиме локально]] · 2 h · P8
- [[L08-02-producer-keys-partitions|L08-02 Producer — ключи, partitions, ordering]] · 2 h · P8
- [[L08-03-consumer-groups|L08-03 Consumer и consumer groups]] · 1.5 h · P8
- [[L08-04-schema-registry-avro|L08-04 Schema Registry и Avro/JSON Schema]] · 2 h · P8
- [[L08-05-structured-streaming-basics|L08-05 Spark Structured Streaming basics]] · 2.5 h · P8
- [[L08-06-watermark-late-events|L08-06 Watermark, late events, windows]] · 2.5 h · P8
- [[L08-07-duplicate-handling-dlq|L08-07 Duplicate handling и DLQ]] · 2 h · P8
- [[L08-08-replay-offset-management|L08-08 Replay и offset management]] · 2 h · P8

### Phase 09 — AWS, IaC, security, cost
- [[L09-01-aws-free-tier-setup|L09-01 AWS Free Tier setup, CLI, профили]] · 1.5 h · P12
- [[L09-02-localstack-aws-mocks|L09-02 LocalStack для AWS-моков]] · 1.5 h · P12
- [[L09-03-terraform-s3-basics|L09-03 Terraform basics — S3 bucket]] · 2 h · P12
- [[L09-04-terraform-glue-athena|L09-04 Terraform — Glue Catalog + Athena workgroup]] · 2.5 h · P12
- [[L09-05-iam-least-privilege|L09-05 IAM least privilege для pipeline]] · 2 h · P12
- [[L09-06-secrets-manager-github-oidc|L09-06 AWS Secrets Manager + GitHub OIDC]] · 2 h · P12
- [[L09-07-s3-lifecycle-cost|L09-07 S3 lifecycle, Intelligent-Tiering, cost defense]] · 1.5 h · P12
- [[L09-08-mwaa-emr-serverless-adr|L09-08 MWAA vs EMR Serverless — ADR обзор]] · 2 h · P12

### Phase 10 — Quality, observability, governance
- [[L10-01-quality-dimensions-severity|L10-01 Quality dimensions и severity P0–P3]] · 1.5 h · P5
- [[L10-02-dbt-expectations-advanced|L10-02 dbt-expectations advanced]] · 2 h · P5
- [[L10-03-great-expectations-checkpoints|L10-03 Great Expectations — checkpoint flow]] · 2 h · P5
- [[L10-04-openlineage-marquez|L10-04 OpenLineage + Marquez локально]] · 2 h · P11
- [[L10-05-freshness-volume-alerts|L10-05 Freshness, volume, alerts]] · 1.5 h · P11
- [[L10-06-incident-simulation-postmortem|L10-06 Incident simulation + postmortem]] · 2 h · P11

### Phase 11 — Capstone & system design
- [[L11-01-requirements-architecture-matrix|L11-01 Requirements → architecture matrix]] · 2 h · P13
- [[L11-02-adr-practice|L11-02 ADR практика — 5 ключевых решений]] · 2 h · P13
- [[L11-03-cost-defense-aws|L11-03 Cost defense на AWS]] · 2 h · P13
- [[L11-04-security-governance-review|L11-04 Security и governance review]] · 2 h · P13
- [[L11-05-demo-design-defense|L11-05 10-min demo и 30-min design defense]] · 3 h · P13
- [[L11-06-mock-interview-round|L11-06 Mock interview round]] · 2 h · P13

---

**Total: 99 уроков, ~182 учебных часа.** При 10–12 ч/неделя — укладывается в 16–18 месяцев.
