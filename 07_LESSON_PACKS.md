# Lesson Packs

> [!warning] Этот файл — каркасный обзор уроков из v0 курса (до 2026-04-27). Полные интерактивные уроки живут в [[00_LESSON_INDEX|lessons/]].
>
> Используй [[00_LESSON_INDEX]] для навигации по реальным урокам со sandbox, quiz, anki и Excalidraw. Этот файл оставлен как **архив исходных формулировок** и mapping старых модулей на новые `L0X-XX` коды:
>
> | Старый модуль | Новые уроки |
> |---|---|
> | Module 0 | [[L00-01-git-as-engineering-tool]] … [[L00-07-ai-code-review-loop]] |
> | Module 1 | [[L01-01-cte-and-readable-sql]] … [[L01-10-sql-mystery-revenue-mismatch]] |
> | Module 2 | (M2 — Phase 02 уроки появятся в milestone M2) |
> | Module 3+ | см. план vault'а в `~/.claude/plans/ancient-plotting-frog.md` |

---

## (legacy v0) Структура урока

Это основной учебный слой курса. Каждый урок устроен одинаково:

- `Learn` - конкретный существующий ресурс.
- `Extract` - что именно взять из ресурса.
- `Do` - упражнение для закрепления.
- `Interactive` - сценарий, где нужно принять решение или отдебажить проблему.
- `Form questions` - вопросы для формы/самопроверки.
- `Project artifact` - что должно появиться в `retail-360-data-platform`.

Урок не закрывается просмотром видео или чтением docs. Урок закрывается только после project artifact и проверки.

## Module 0. Course setup and baseline

### Lesson 0.1. Создать рабочую систему курса

Learn:

- Git Book, Getting Started: https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control
- GitHub Actions overview: https://docs.github.com/actions/automating-your-workflow-with-github-actions

Extract:

- repository, commit, branch, remote;
- зачем история изменений нужна data pipelines;
- как вести issues/PR даже в solo-learning проекте.

Do:

1. Создай repo `retail-360-data-platform`.
2. Создай folders:

```text
data/raw
data/processed
docs/adr
docs/runbooks
docs/reviews
notebooks
src
tests
```

3. Создай `README.md`, `CHANGELOG.md`, `docs/adr/0001-course-project-shape.md`.

Interactive:

Тебе дали zip с кодом без Git, README и requirements. Нужно превратить его в reproducible project. Запиши 10 проблем и порядок исправления.

Form questions:

1. Чем commit отличается от checkpoint в твоей голове?
2. Какие файлы нельзя коммитить в data project?
3. Почему data engineer должен писать README раньше, чем проект "готов"?
4. Что должен сделать другой человек после clean clone?
5. Какой минимальный evidence доказывает, что проект воспроизводим?

Project artifact:

- initial repo tree;
- first ADR;
- README with setup/run/test placeholders.

### Lesson 0.2. Python environment and first smoke test

Learn:

- Python tutorial: https://docs.python.org/3/tutorial/
- Python Packaging User Guide: https://packaging.python.org/en/latest
- pytest docs: https://docs.pytest.org/

Extract:

- `venv`, dependencies, modules;
- почему tests должны запускаться без ручного состояния;
- как `tmp_path` помогает тестировать file pipelines.

Do:

1. Создай Python project skeleton.
2. Добавь функцию `normalize_column_name(name: str) -> str`.
3. Напиши 5 pytest cases.
4. Добавь `make test` или `just test`.

Interactive:

Тест проходит у тебя, но падает у другого человека из-за absolute path. Найди, как сделать test isolated.

Form questions:

1. Почему `tmp_path` лучше, чем писать test files в `data/raw`?
2. Что должно быть в dependency file?
3. Чем unit test отличается от integration test в ingestion pipeline?
4. Почему нельзя тестировать только happy path?
5. Что означает deterministic test?

Project artifact:

- `src/retail360/`;
- `tests/test_normalize.py`;
- `pyproject.toml` or dependency file;
- command to run tests.

### Lesson 0.3. Local SQL sandbox

Learn:

- PostgreSQL docs: https://www.postgresql.org/docs/current/
- DuckDB docs: https://duckdb.org/docs/

Extract:

- когда использовать Postgres, когда DuckDB;
- tables, constraints, copy/load basics;
- SQL as reproducible transformation, not BI scratchpad.

Do:

1. Создай `orders.csv`, `customers.csv`, `payments.csv`.
2. Загрузи в Postgres или DuckDB.
3. Напиши первый mart `daily_revenue`.
4. Добавь smoke query test: row count > 0, revenue >= 0.

Interactive:

`daily_revenue` внезапно вырос в 2 раза. Тебе дают только raw tables. Найди 3 вероятные причины и напиши SQL checks.

Form questions:

1. Что такое grain таблицы?
2. Почему `order_items` может раздуть revenue при join?
3. Где должны жить raw tables, staging tables, marts?
4. Какие constraints ты бы добавил к `orders`?
5. Почему BI-запрос не равен production transformation?

Project artifact:

- `sql/001_create_raw_tables.sql`;
- `sql/010_daily_revenue.sql`;
- documented checks.

## Module 1. SQL and data modeling

### Lesson 1.1. Window functions for analytics engineering

Learn:

- Practice Window Functions: https://www.practicewindowfunctions.com/
- PostgreSQL window functions: https://www.postgresql.org/docs/current/tutorial-window.html

Extract:

- `row_number`, `rank`, `dense_rank`;
- `lag`, `lead`;
- running totals;
- partition vs order;
- frame clauses.

Do:

1. Solve at least 15 Practice Window Functions exercises.
2. In Retail 360, create:
   - first order per customer;
   - previous order date;
   - days since previous order;
   - running customer revenue.

Interactive:

Customer retention metric is wrong because two orders have the same timestamp. Decide tie-breaker and explain consequence.

Form questions:

1. Difference between `row_number`, `rank`, `dense_rank`.
2. Why does `lag` need deterministic ordering?
3. What does `partition by customer_id order by order_ts` mean?
4. When can a window frame change result unexpectedly?
5. How do you deduplicate latest record per business key?

Project artifact:

- `sql/020_customer_order_windows.sql`;
- `docs/reviews/window-functions-retention.md`;
- 5 retrieval cards.

### Lesson 1.2. Grain, facts, dimensions

Learn:

- Kimball Group resources: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/
- dbt Analytics Engineering overview: https://www.getdbt.com/analytics-engineering

Extract:

- business process;
- grain declaration;
- facts vs dimensions;
- conformed dimensions;
- why metric definitions belong near transformations.

Do:

1. Define grain for `fct_orders`, `fct_order_items`, `dim_customers`, `dim_products`, `fct_payments`.
2. Write marts for revenue, refund rate, average order value.

Interactive:

Product asks for "daily active buyers", finance asks for "recognized revenue". Create two metric definitions and identify where they will disagree.

Form questions:

1. What is the grain of `fct_order_items`?
2. Why can a fact table have foreign keys to dimensions?
3. What is the risk of one wide reporting table?
4. What is a slowly changing dimension?
5. Where should metric exclusions be documented?

Project artifact:

- `docs/metric_catalog.md`;
- `docs/adr/0002-retail360-dimensional-model.md`;
- SQL marts for core metrics.

### Lesson 1.3. EXPLAIN, indexes and performance

Learn:

- PostgreSQL EXPLAIN: https://www.postgresql.org/docs/current/using-explain.html
- PostgreSQL indexes: https://www.postgresql.org/docs/current/indexes.html

Extract:

- sequential scan vs index scan;
- join strategies at a high level;
- why indexes help reads but cost writes/storage;
- why performance work needs workload.

Do:

1. Create a slow query: customer revenue by month with joins.
2. Capture `EXPLAIN`.
3. Add one index.
4. Capture before/after.
5. Explain why the index helps or does not help.

Interactive:

You can add only one index for a dashboard used every morning. Given 5 queries, choose one index and defend the choice.

Form questions:

1. Why is "add index to every join key" not a strategy?
2. What does `EXPLAIN` show that runtime alone does not?
3. What is the write-side cost of indexes?
4. Why does selectivity matter?
5. When is denormalization a performance strategy?

Project artifact:

- `docs/performance/explain-before-after.md`;
- SQL file with index experiment.

## Module 2. Python ingestion

### Lesson 2.1. API client with pagination and timeouts

Learn:

- Python errors/exceptions: https://docs.python.org/3/tutorial/errors.html
- pytest fixtures: https://docs.pytest.org/en/stable/how-to/fixtures.html
- OpenAQ API docs as possible source: https://docs.openaq.org/

Extract:

- explicit timeout;
- pagination loop;
- structured errors;
- testable client design.

Do:

1. Write `ApiClient.fetch_pages(endpoint, params)`.
2. Store each response in `data/raw/api/<source>/<date>/`.
3. Add tests for one page, multiple pages, empty page, timeout/error.

Interactive:

API returns page 1 and page 3, but page 2 fails. Decide whether to commit partial raw data or fail the run.

Form questions:

1. Why should every HTTP request have a timeout?
2. What metadata belongs in raw API extract?
3. Difference between retryable and non-retryable errors?
4. Why should raw data be immutable?
5. How do you test pagination without calling real API?

Project artifact:

- `src/retail360/ingestion/api_client.py`;
- `tests/test_api_client.py`;
- raw extract manifest.

### Lesson 2.2. Idempotency and manifest

Learn:

- Data Engineering Zoomcamp ingestion workshop: https://github.com/DataTalksClub/data-engineering-zoomcamp
- Fundamentals of Data Engineering: https://www.oreilly.com/library/view/fundamentals-of-data/9781098108298/

Extract:

- idempotency;
- run metadata;
- checksums;
- source audit columns;
- rerun safety.

Do:

1. Add manifest fields: `run_id`, `source`, `source_uri`, `extracted_at`, `row_count`, `checksum`, `status`.
2. Rerun the same date twice.
3. Prove no duplicate publish happens.

Interactive:

Pipeline crashed after writing raw file but before loading table. Design recovery behavior.

Form questions:

1. What makes an ingestion job idempotent?
2. Why is `append` dangerous without natural key or run boundary?
3. What is a checksum useful for?
4. What should happen if row count changes for same source/date?
5. What evidence proves rerun safety?

Project artifact:

- `manifests/`;
- `docs/runbooks/recover-partial-ingestion.md`;
- idempotency test.

### Lesson 2.3. Bad records and quarantine

Learn:

- Great Expectations docs: https://docs.greatexpectations.io/
- pytest parametrization: https://docs.pytest.org/en/stable/how-to/parametrize.html

Extract:

- validation vs transformation;
- quarantine table/files;
- severity;
- regression fixtures from real bad data.

Do:

1. Create bad input rows: missing customer id, negative quantity, invalid timestamp, duplicate order id.
2. Write validation function.
3. Send invalid rows to quarantine with reason.
4. Add parametrized tests.

Interactive:

2% of records fail validation during Black Friday. Should pipeline fail hard, quarantine, or publish partial? Define decision rule.

Form questions:

1. Which data errors should block publish?
2. What belongs in a quarantine record?
3. Why is silent row dropping dangerous?
4. How do you turn a production bug into a regression test?
5. Who owns fixing bad source data?

Project artifact:

- `src/retail360/quality/validate_raw.py`;
- `data/quarantine/`;
- validation test matrix.

## Module 3. Docker and CI

### Lesson 3.1. Dockerize the ingestion app

Learn:

- Dockerfile best practices: https://docs.docker.com/build/building/best-practices/
- Docker Compose quickstart: https://docs.docker.com/compose/gettingstarted/

Extract:

- image vs container;
- build-time vs run-time config;
- `.dockerignore`;
- health checks;
- named volumes.

Do:

1. Write Dockerfile for ingestion app.
2. Write Compose with app + Postgres.
3. Move config to environment variables.
4. Run pipeline inside container.

Interactive:

Container starts before Postgres is ready. Fix with health check or retry logic and explain where each belongs.

Form questions:

1. What should be baked into image vs passed at runtime?
2. Why use `.dockerignore`?
3. Why are containers expected to be ephemeral?
4. What is a Compose network?
5. Why can `localhost` be wrong inside a container?

Project artifact:

- `Dockerfile`;
- `compose.yml`;
- `.dockerignore`;
- container run instructions.

### Lesson 3.2. CI as learning guardrail

Learn:

- GitHub Actions docs: https://docs.github.com/actions/automating-your-workflow-with-github-actions

Extract:

- workflow, job, step;
- trigger on pull request;
- run tests in clean environment;
- artifacts/logs.

Do:

1. Add workflow: install dependencies, run tests, optionally build Docker image.
2. Break one test intentionally and inspect CI failure.
3. Fix it.

Interactive:

CI passes but local fails due to missing environment variable. Decide which config should be defaulted, mocked or required.

Form questions:

1. Why is CI stronger evidence than local tests only?
2. What should run on every PR?
3. Why should CI avoid real secrets for unit tests?
4. What is the difference between job and step?
5. What failure should block merge?

Project artifact:

- `.github/workflows/ci.yml`;
- `docs/reviews/first-ci-failure.md`.

## Module 4. Batch storage and lake layout

### Lesson 4.1. CSV vs Parquet and columnar thinking

Learn:

- Apache Parquet docs: https://parquet.apache.org/docs/
- DuckDB Parquet docs: https://duckdb.org/docs/data/parquet/overview
- NYC TLC Trip Record Data: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

Extract:

- columnar storage;
- compression;
- predicate/column pruning;
- why Parquet is common for analytics.

Do:

1. Load a monthly NYC TLC Parquet file or generated Retail data.
2. Convert a CSV sample to Parquet.
3. Compare file size and query time for select all columns, select 3 columns, filter by date.

Interactive:

Stakeholder wants raw data in Excel because it is "simpler". Explain why raw zone can preserve CSV while analytics zone uses Parquet.

Form questions:

1. Why is Parquet efficient for analytical queries?
2. When is CSV still useful?
3. What is column pruning?
4. What does compression trade off?
5. What evidence should support storage format choice?

Project artifact:

- `docs/performance/csv-vs-parquet.md`;
- `data/bronze/` layout.

### Lesson 4.2. Partitioning and backfill

Learn:

- BigQuery partitioned tables: https://cloud.google.com/bigquery/docs/partitioned-tables
- Spark performance tuning: https://spark.apache.org/docs/latest/sql-performance-tuning.html

Extract:

- partition by date;
- high-cardinality partition anti-pattern;
- overwrite partition vs append;
- backfill boundary.

Do:

1. Partition orders by `order_date`.
2. Backfill last 7 days.
3. Add late-arriving order for 3 days ago.
4. Reprocess only affected partition.

Interactive:

A bug affected 45 days of revenue. Design backfill plan with dependencies and validation.

Form questions:

1. Why is `customer_id` usually a bad partition key?
2. What is partition pruning?
3. What must be true before overwriting a partition?
4. How does late data affect daily marts?
5. What should a backfill runbook contain?

Project artifact:

- partitioned bronze/silver layout;
- `docs/runbooks/backfill-orders.md`;
- audit query for before/after row counts.

## Module 5. dbt analytics engineering

### Lesson 5.1. dbt sources, staging, refs

Learn:

- dbt Learn: https://learn.getdbt.com/
- dbt models docs: https://docs.getdbt.com/docs/build/models
- dbt sources docs: https://docs.getdbt.com/docs/build/sources

Extract:

- `source`;
- `ref`;
- staging naming;
- model DAG;
- separation of source/staging/mart.

Do:

1. Create dbt project.
2. Define sources for raw Retail tables.
3. Create staging models: `stg_orders`, `stg_customers`, `stg_payments`, `stg_products`.
4. Create first mart `fct_orders`.

Interactive:

Analyst joins raw source table directly in mart. Review the PR and explain why staging layer exists.

Form questions:

1. What is the difference between `source` and `ref`?
2. What transformations belong in staging?
3. Why should marts not point directly at raw sources?
4. How does dbt build lineage?
5. What is the minimum useful dbt model description?

Project artifact:

- `dbt_project.yml`;
- `models/staging/`;
- `models/marts/fct_orders.sql`.

### Lesson 5.2. dbt tests, docs, freshness

Learn:

- dbt data tests: https://docs.getdbt.com/docs/build/data-tests
- dbt source freshness: https://docs.getdbt.com/docs/deploy/source-freshness
- dbt docs: https://docs.getdbt.com/docs/build/documentation

Extract:

- generic tests;
- custom tests;
- freshness;
- docs site;
- failing tests as feedback.

Do:

1. Add tests: unique, not_null, relationships, accepted_values.
2. Add freshness to sources.
3. Generate docs.
4. Introduce bad data and observe failure.

Interactive:

`relationships` test fails for 0.5% rows. Decide whether to block publish, quarantine, or allow with warning.

Form questions:

1. Which dbt tests protect against duplicate facts?
2. What is source freshness measuring?
3. Why does documentation belong with model code?
4. When is a custom test better than generic?
5. What should happen when `dbt build` fails in CI?

Project artifact:

- `schema.yml` tests/docs;
- `docs/reviews/dbt-test-failure.md`;
- CI step for `dbt build`.

### Lesson 5.3. Snapshots and incremental models

Learn:

- dbt snapshots: https://docs.getdbt.com/docs/build/snapshots
- dbt incremental models: https://docs.getdbt.com/docs/build/incremental-models

Extract:

- snapshot vs incremental;
- unique key;
- merge strategy;
- full refresh;
- late-arriving data risk.

Do:

1. Snapshot `customers`.
2. Create incremental `fct_events_daily`.
3. Add duplicate/late event fixture.
4. Document full-refresh strategy.

Interactive:

Incremental model missed updates because filter used `created_at`, not `updated_at`. Debug and fix.

Form questions:

1. When should you use snapshot instead of incremental model?
2. What is a unique key in incremental model?
3. Why is full-refresh strategy required?
4. How can late data break incremental logic?
5. How do you test incremental behavior?

Project artifact:

- snapshot model;
- incremental model;
- `docs/adr/0003-incremental-events-strategy.md`.

## Module 6. Orchestration

### Lesson 6.1. Airflow TaskFlow DAG

Learn:

- Airflow TaskFlow tutorial: https://airflow.apache.org/docs/apache-airflow/stable/tutorial/taskflow.html
- Airflow dynamic task mapping: https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/dynamic-task-mapping.html
- Astronomer Academy: https://academy.astronomer.io/

Extract:

- DAG, task, schedule;
- dependencies;
- retry;
- dynamic mapping;
- why business logic should live outside DAG file.

Do:

1. Create DAG: ingest -> validate -> run dbt -> publish -> notify.
2. Add retry only where idempotent.
3. Use dynamic task mapping for multiple input files.

Interactive:

Task succeeds but downstream table is empty. Logs show no exception. Add checks that make silent failure visible.

Form questions:

1. What should not be inside a DAG file?
2. Why can retry be dangerous?
3. What is dynamic task mapping useful for?
4. How do you decide task boundaries?
5. What logs would you want during incident?

Project artifact:

- `dags/retail360_daily.py`;
- `docs/runbooks/airflow-daily-pipeline.md`.

### Lesson 6.2. Backfills and recovery

Learn:

- Airflow docs: https://airflow.apache.org/docs/
- Data Engineering Zoomcamp orchestration module: https://github.com/DataTalksClub/data-engineering-zoomcamp

Extract:

- scheduled interval;
- logical date;
- catchup/backfill;
- rerun safety;
- recovery path.

Do:

1. Backfill 30 days.
2. Simulate failure on day 12.
3. Rerun only failed interval.
4. Prove no duplicates.

Interactive:

Finance asks to rerun last quarter after metric logic changed. Write backfill plan with risk checklist.

Form questions:

1. What is logical date?
2. Why does backfill require idempotency?
3. What should be validated after backfill?
4. How do downstream dependencies affect rerun?
5. What should be in a recovery runbook?

Project artifact:

- backfill command notes;
- `docs/runbooks/quarterly-backfill.md`;
- audit reconciliation query.

## Module 7. Spark and lakehouse

### Lesson 7.1. PySpark DataFrame jobs

Learn:

- Spark SQL/DataFrame docs: https://spark.apache.org/docs/latest/sql-programming-guide.html
- PySpark getting started: https://spark.apache.org/docs/latest/api/python/getting_started/index.html

Extract:

- DataFrame transformations;
- lazy evaluation;
- actions;
- `explain`;
- when Spark is not needed.

Do:

1. Create Spark job for product/day aggregates.
2. Run equivalent DuckDB query.
3. Compare complexity and runtime.
4. Add transformation tests.

Interactive:

Dataset has 500k rows. Should you use Spark? Give decision based on data size, team skill, infra, latency, cost.

Form questions:

1. What is lazy evaluation?
2. What is an action?
3. Why is `collect()` dangerous?
4. When is DuckDB/Postgres better than Spark?
5. What does `explain` help you see?

Project artifact:

- `spark/jobs/product_daily.py`;
- `docs/performance/spark-vs-duckdb.md`.

### Lesson 7.2. Joins, shuffle, skew

Learn:

- Spark performance tuning: https://spark.apache.org/docs/latest/sql-performance-tuning.html

Extract:

- shuffle;
- broadcast join;
- skew;
- repartition/coalesce;
- file size implications.

Do:

1. Create skewed customer/order dataset.
2. Run join and inspect plan.
3. Apply broadcast where valid.
4. Try salting for skewed key.
5. Document before/after.

Interactive:

One customer has 40% of all events. Job becomes slow. Choose mitigation and explain trade-offs.

Form questions:

1. What causes shuffle?
2. Why can skew ruin parallelism?
3. When is broadcast join safe?
4. Difference between repartition and coalesce?
5. What is the small files problem?

Project artifact:

- skew lab;
- `docs/performance/spark-skew-case-study.md`.

### Lesson 7.3. Iceberg or Delta mini-lab

Learn:

- Apache Iceberg docs: https://iceberg.apache.org/docs/latest/
- Delta Lake docs: https://docs.delta.io/

Extract:

- table format vs file format;
- schema evolution;
- snapshots/time travel concept;
- metadata layer.

Do:

1. Pick Iceberg or Delta.
2. Create table from Parquet.
3. Append data.
4. Evolve schema.
5. Query previous version if supported in your setup.

Interactive:

Team stores only partitioned Parquet files and manually overwrites folders. Explain risks and when table format helps.

Form questions:

1. How is Iceberg/Delta different from Parquet?
2. What problem does table metadata solve?
3. Why is schema evolution hard in plain files?
4. What is time travel useful for?
5. What operational costs do table formats add?

Project artifact:

- `docs/adr/0004-lakehouse-table-format.md`;
- mini-lab notebook/script.

## Module 8. Kafka and streaming

### Lesson 8.1. Kafka fundamentals by building event generator

Learn:

- Apache Kafka intro: https://kafka.apache.org/intro/
- Apache Kafka quickstart: https://kafka.apache.org/quickstart/
- Confluent Developer: https://developer.confluent.io/

Extract:

- topics;
- partitions;
- producers;
- consumers;
- consumer groups;
- offsets.

Do:

1. Run Kafka locally.
2. Create topic `retail.events`.
3. Write event generator: page_view, add_to_cart, checkout, payment.
4. Write consumer that prints and stores events.

Interactive:

You need user-level ordering. Choose partition key and explain what ordering Kafka does and does not guarantee.

Form questions:

1. What is a topic?
2. What is a partition?
3. What is a consumer group?
4. Why does key choice matter?
5. Where are offsets stored/used conceptually?

Project artifact:

- `streaming/producer.py`;
- `streaming/consumer.py`;
- `docs/adr/0005-kafka-partition-key.md`.

### Lesson 8.2. Late, duplicate and poison events

Learn:

- Spark Structured Streaming guide: https://spark.apache.org/docs/latest/streaming/index.html
- Kafka docs: https://kafka.apache.org/documentation/

Extract:

- event time vs processing time;
- watermark;
- checkpoint;
- duplicate event handling;
- DLQ.

Do:

1. Generate duplicate events.
2. Generate late events.
3. Generate invalid poison event.
4. Add deduplication policy.
5. Add DLQ file/topic.

Interactive:

Late checkout event arrives after daily revenue dashboard has published. Decide whether to correct history, publish adjustment, or ignore based on business rule.

Form questions:

1. Event time vs processing time?
2. What is watermark for?
3. Why are duplicates normal in distributed systems?
4. What belongs in DLQ?
5. What does checkpointing protect?

Project artifact:

- streaming aggregation;
- duplicate/late event tests;
- `docs/runbooks/replay-stream.md`.

## Module 9. Cloud, IaC and CI/CD

### Lesson 9.1. Terraform minimal platform

Learn:

- Terraform intro: https://developer.hashicorp.com/terraform/intro
- Terraform language: https://developer.hashicorp.com/terraform/language

Extract:

- provider;
- resource;
- variable;
- output;
- state;
- plan/apply/destroy.

Do:

1. Choose one cloud.
2. Terraform creates object storage bucket, warehouse dataset/schema, service account/role.
3. Add `terraform fmt` and `validate`.

Interactive:

Terraform state differs from cloud reality because someone changed resource in UI. Decide recovery process.

Form questions:

1. What is Terraform state?
2. Why is `plan` reviewed before `apply`?
3. What should be a variable?
4. What should be an output?
5. Why is clickops risky?

Project artifact:

- `infra/terraform/`;
- `docs/adr/0006-cloud-platform-choice.md`.

### Lesson 9.2. IAM, secrets and cost

Learn:

- AWS S3 docs: https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html
- Google Cloud Storage docs: https://cloud.google.com/storage/docs/introduction
- BigQuery docs: https://cloud.google.com/bigquery/docs/introduction
- Snowflake docs: https://docs.snowflake.com/

Extract:

- least privilege;
- service account;
- secrets handling;
- storage lifecycle;
- cost estimate.

Do:

1. Create least-privilege access for pipeline.
2. Move secrets to CI/cloud secret mechanism.
3. Add cost estimate note.
4. Add cleanup command/runbook.

Interactive:

A CI token can delete every bucket in the account. Review IAM and reduce blast radius.

Form questions:

1. What does least privilege mean in a data pipeline?
2. Why should secrets not live in committed `.env`?
3. What can cause unexpected warehouse cost?
4. What resource lifecycle policy would you set?
5. What is blast radius?

Project artifact:

- IAM review note;
- cost estimate;
- cleanup runbook.

## Module 10. Quality, observability, lineage

### Lesson 10.1. Quality gates

Learn:

- dbt data tests: https://docs.getdbt.com/docs/build/data-tests
- Great Expectations docs: https://docs.greatexpectations.io/
- Soda docs: https://docs.soda.io/

Extract:

- quality dimensions;
- hard gate vs alert;
- checkpoint/suite concept;
- Data Docs/reporting concept.

Do:

1. Define quality checks for orders, payments, customers, events.
2. Classify severity P0-P3.
3. Add failing dataset.
4. Make pipeline block publish for P0/P1.

Interactive:

Completeness drops 8%, but dashboard deadline is in 10 minutes. Decide publish/block/escalate with severity rules.

Form questions:

1. Difference between freshness and completeness?
2. Which checks should block publish?
3. Why can too many alerts be harmful?
4. What is an actionable alert?
5. How does quality ownership work?

Project artifact:

- quality rules;
- failing quality report;
- `docs/runbooks/data-quality-incident.md`.

### Lesson 10.2. Observability and incident response

Learn:

- OpenLineage docs: https://openlineage.io/docs/
- OpenTelemetry docs: https://opentelemetry.io/docs/
- Google SRE books: https://sre.google/books/

Extract:

- logs, metrics, traces vocabulary;
- freshness, volume, failure rate;
- lineage;
- SLO;
- postmortem.

Do:

1. Add pipeline status log.
2. Track row counts and freshness.
3. Create simple dashboard/table for pipeline health.
4. Simulate incident and write postmortem.

Interactive:

Dashboard numbers are stale but pipeline status is green. Find missing observability signal.

Form questions:

1. Why can "job succeeded" still mean "data is bad"?
2. What is freshness SLO?
3. What is lineage useful for during incident?
4. What should be in postmortem?
5. What alert would you delete?

Project artifact:

- `docs/postmortems/`;
- health table/dashboard;
- lineage note or integration.

## Module 11. Capstone and system design

### Lesson 11.1. Requirements to architecture

Learn:

- Fundamentals of Data Engineering: https://www.oreilly.com/library/view/fundamentals-of-data/9781098108298/
- Designing Data-Intensive Applications: https://dataintensive.net/
- Google Cloud Architecture Framework: https://cloud.google.com/architecture/framework

Extract:

- start from requirements, not tools;
- latency, scale, consumers, quality, cost;
- batch vs streaming;
- warehouse vs lakehouse;
- reliability and recovery.

Do:

1. Write capstone requirements.
2. Draw architecture.
3. Create decision matrix for ingestion, storage, transformations, orchestration, quality, observability, cloud.

Interactive:

Stakeholder says "we need real-time". Ask 10 clarification questions and decide if streaming is justified.

Form questions:

1. What requirement would force streaming?
2. What requirement would make batch enough?
3. Why should architecture start with consumers?
4. What is recovery point for this platform?
5. What is the most expensive design choice?

Project artifact:

- `docs/capstone/requirements.md`;
- `docs/capstone/architecture.md`;
- decision matrix.

### Lesson 11.2. Design defense and portfolio packaging

Learn:

- Data Engineering Zoomcamp final project pattern: https://github.com/DataTalksClub/data-engineering-zoomcamp
- GitHub README guide: https://docs.github.com/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes

Extract:

- portfolio should show decisions and evidence;
- reviewers need quick setup path;
- demo should show failure handling, not only happy path.

Do:

1. Write final README.
2. Add architecture diagram.
3. Add screenshots/log samples.
4. Add runbook.
5. Add 10-minute demo script.
6. Prepare 30-minute mock interview.

Interactive:

Reviewer says your project is over-engineered. Defend what is justified and remove what is not.

Form questions:

1. What problem does your platform solve?
2. What trade-off are you least comfortable with?
3. How do you backfill?
4. How do you detect silent data failure?
5. How would you reduce cost by 50%?
6. What would you build next?

Project artifact:

- final portfolio README;
- demo script;
- design defense answers;
- review checklist.

