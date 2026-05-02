# Resource Map

Это не список ссылок. Это карта ресурсов: что брать, зачем, в какой фазе, какой результат получить.

Срез актуальности: 2026-04-28. Приоритет отдан официальным docs, бесплатным практическим курсам и ресурсам, которые дают hands-on результат.

> [!info] Cloud track: AWS-only
> Курс закреплён за **AWS** как единственным cloud-провайдером (LocalStack локально + AWS Free Tier для редких реальных вызовов). Разделы про GCP / BigQuery / Snowflake / Azure ниже сохранены как **reference-only** — НЕ выполняй их labs. Если нужен managed warehouse как концепт — читай как теорию, делай в Postgres + DuckDB + Iceberg на MinIO. AWS-секции (S3, Glue, Athena, MWAA, EMR Serverless, IAM, Terraform-AWS) — единственные, которые реально проходить.
>
> **Free-budget rule:** платные labs не выполняем. Confluent Developer (free tier), dbt Learn (free), DataTalks Zoomcamp, Astronomer Academy (free), AWS Free Tier — это весь paid-resources scope. Если ресурс требует платного аккаунта — `_deferred_for_later.md` или skip.

## Как из ресурсов собран курс

Я использую ресурсы не как "playlist", а как сырье для учебного процесса:

- Data Engineering Zoomcamp дает широкий hands-on skeleton: Docker/Terraform, orchestration, ingestion, warehouse, dbt, Spark, streaming, final project.
- Официальные docs дают точные semantics и актуальные API: dbt, Airflow/Dagster, Spark, Kafka, Terraform, Docker.
- Практические тренажеры закрывают узкие навыки: SQL/window functions, pytest, dbt tests, Kafka clients.
- Книги дают mental models: lifecycle, dimensional modeling, distributed systems.
- Public datasets дают реалистичный материал для backfill, partitioning, quality, streaming и warehouse design.

Правило: если ресурс не приводит к runnable artifact, он используется только как reference или depth reading.

## Resource choreography by phase

| Фаза | Primary existing resource | Что взять | Что построить |
|---|---|---|---|
| 0. Baseline | Git Book, Python docs, Docker Get Started | Git workflow, venv, modules, Docker basics | Reproducible local repo with test and first pipeline |
| 1. SQL/modeling | PostgreSQL docs, Practice Window Functions, Kimball | window functions, EXPLAIN, grain, facts/dimensions | Retail marts with documented grain and 15 SQL business answers |
| 2. Python ingestion | Python docs, PyPA, pytest, DE Zoomcamp ingestion workshop | API client, packaging, tests, retries | Idempotent ingestion CLI with manifest |
| 3. Containers/CI | Docker docs, GitHub Actions docs, DE Zoomcamp Docker/Terraform module | Compose, images, CI jobs | Dockerized local platform with CI |
| 4. Storage/batch | Parquet docs, DuckDB docs, Fundamentals of DE | raw/bronze/silver/gold, Parquet, partitioning | Batch lake layout and CSV vs Parquet benchmark |
| 5. dbt | dbt Learn, dbt docs, dbt Analytics Engineering guide | sources, refs, tests, snapshots, incremental models, docs | dbt warehouse with tests, docs, lineage |
| 6. Orchestration | Airflow docs or Dagster docs, Astronomer/Dagster University | schedules, retries, backfills, sensors/assets | Production-like DAG/assets plus runbook |
| 7. Spark/lakehouse | Spark docs, Databricks Academy/docs, Iceberg/Delta docs | DataFrames, shuffles, joins, partitioning, table formats | Spark job with performance note and lakehouse lab |
| 8. Streaming | Kafka docs, Confluent Developer, Spark Structured Streaming docs | topics, partitions, offsets, consumers, watermarks, DLQ | Event pipeline with duplicate/late handling |
| 9. Cloud/IaC | Terraform docs, chosen cloud docs, GitHub Actions | write/plan/apply, IAM, storage, warehouse, CI plan | Minimal cloud deployment |
| 10. Quality/observability | dbt data tests, Great Expectations/Soda, OpenLineage, OpenTelemetry | quality assertions, freshness, lineage, logs/metrics | Quality gates, dashboard, incident postmortem |
| 11. Capstone | Fundamentals of DE, DDIA, cloud well-architected materials | architecture trade-offs, reliability, cost, recovery | End-to-end platform and design defense |

## Как проходить внешний курс без копирования

Для каждого lesson:

1. Выпиши learning objective.
2. Повтори минимальный пример.
3. Перенеси идею в `Retail 360`.
4. Добавь failure case.
5. Проведи review.
6. Запиши 2-5 retrieval cards.

Пример:

```text
Внешний lesson: dbt generic tests.
Не копировать: только пример orders из курса.
Перенести: fct_orders, dim_customers, fct_payments в Retail 360.
Failure case: duplicate order_id and orphan customer_id.
Review: почему unique/not_null/relationships достаточно или недостаточно?
Artifact: tests in schema.yml plus failing-records note.
```

## Course spines

### Data Engineering Zoomcamp by DataTalks.Club

URL: https://github.com/DataTalksClub/data-engineering-zoomcamp

Роль: основной бесплатный практический spine для полного DE-трека.

Использовать в фазах:

- Фаза 0: Docker, environment, project structure.
- Фаза 2: ingestion.
- Фаза 5: warehouse/dbt ideas.
- Фаза 6: orchestration.
- Фаза 9: cloud/Terraform.
- Фаза 11: project framing.

Как использовать:

- Не проходи пассивно "неделя за неделей".
- Бери modules как scaffolding, но привязывай labs к `Retail 360`.
- После каждого модуля делай собственный variant, не копируй NYC taxi pipeline как финальный проект.

Выход:

- Минимум 3 проекта: batch ingestion, warehouse/dbt, orchestration/cloud.

### DeepLearning.AI Data Engineering courses with Joe Reis

URL: https://www.deeplearning.ai/

Роль: conceptual framing и modern DE lifecycle от автора `Fundamentals of Data Engineering`.

Использовать:

- Перед фазами 4, 9, 10, 11.

Как использовать:

- Смотреть как architecture lens, а не как hands-on замену.
- После каждого блока писать ADR: "что это меняет в моем проекте?"

Выход:

- Лучше сформулированные decisions по lifecycle, architecture, stakeholders.

### IBM Data Engineering Professional Certificate

URL: https://www.coursera.org/professional-certificates/ibm-data-engineer

Роль: structured beginner-to-intermediate path, если нужна внешняя дисциплина.

Использовать:

- Как дополнительный spine для новичка в Linux/Python/SQL/ETL.

Ограничение:

- Не заменяет production-like capstone.
- Брать выборочно, если уже силен в SQL/Python.

### Google Cloud Skills Boost Data Engineer path

URL: https://www.cloudskillsboost.google/

Роль: cloud hands-on labs, особенно GCP/BigQuery/Dataflow/GCS.

Использовать:

- Фаза 9 и capstone cloud deployment.

Как использовать:

- Выбрать 3-5 labs, которые соответствуют твоему проекту.
- После lab повторить без guided UI в своем Terraform/project repo.

## Core books and depth resources

### Fundamentals of Data Engineering

URL: https://www.oreilly.com/library/view/fundamentals-of-data/9781098108298/

Роль: главная книга для lifecycle, architecture, stakeholders, data maturity, operational thinking.

Использовать:

- Читать параллельно всему треку.
- По каждой главе писать 1 ADR или 1 architecture checklist для Retail 360.

Не использовать:

- Как замену коду. Книга дает mental models, не skill by itself.

### Designing Data-Intensive Applications

URL: https://dataintensive.net/

Роль: глубокие mental models: reliability, scalability, replication, partitioning, transactions, streams.

Использовать:

- Фазы 7, 8, 10, 11.
- Читать выборочно: storage/retrieval, batch/stream, consistency, distributed systems.

Выход:

- System design answers становятся глубже: ты объясняешь не только tool API, но и фундаментальные trade-offs.

### The Data Warehouse Toolkit / Kimball dimensional modeling

URL: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/books/data-warehouse-dw-toolkit/

Роль: dimensional modeling, facts/dimensions, grain, business process modeling.

Использовать:

- Фаза 1 и 5.
- Применять к Retail 360: orders, inventory, payments, marketing.

Выход:

- Более зрелые marts и metric definitions.

### Learning Spark

URL: https://www.oreilly.com/library/view/learning-spark-2nd/9781492050032/

Роль: depth resource для Spark.

Использовать:

- Фаза 7.
- Читать вместе с Spark docs и сразу делать labs.

## SQL and data modeling

### PostgreSQL official docs

URL: https://www.postgresql.org/docs/current/

Роль: reference для SQL, indexes, EXPLAIN, transactions.

Использовать:

- Фазы 0-2, 5, 9.
- Каждый раз, когда нужен точный ответ по SQL semantics.

Практика:

- Window functions.
- `EXPLAIN`.
- Indexes.
- Constraints.
- JSONB optional.

### Practice Window Functions

URL: https://www.practicewindowfunctions.com/

Роль: interactive drill для оконных функций.

Использовать:

- Фаза 1.
- 15-30 минут в день, пока window functions не станут автоматическими.

Выход:

- 30+ решенных задач.
- 10 карточек по patterns: ranking, running totals, lag/lead, gaps.

### Mode SQL Tutorial

URL: https://mode.com/sql-tutorial/

Роль: bridge from analyst SQL to advanced analytical SQL.

Использовать:

- Фаза 1, если нужно освежить аналитические паттерны.

### SQLBolt

URL: https://sqlbolt.com/

Роль: быстрый интерактив для базовых SQL gaps.

Использовать:

- Только если диагностика показывает gaps в basic SQL.

## Python and software engineering

### Python official docs

URL: https://docs.python.org/3/tutorial/

Роль: reference для языка.

Использовать:

- Фаза 0-2.
- Сверять syntax/stdlib behavior.

### Python Packaging User Guide

URL: https://packaging.python.org/en/latest/

Роль: environments, dependencies, packaging.

Использовать:

- Фаза 2-3.
- Настроить проект так, чтобы он был installable/testable.

### pytest docs

URL: https://docs.pytest.org/

Роль: testing reference.

Использовать:

- Фаза 2 onward.
- Учить fixtures, parametrization, temp dirs, integration tests.

## Docker, Git, CI

### Git Book

URL: https://git-scm.com/book/en/v2

Роль: Git fundamentals.

Использовать:

- Фаза 0, затем по мере PR/conflicts/rebase.

### Docker docs

URL: https://docs.docker.com/

Роль: official reference для Dockerfile, Compose, build practices.

Использовать:

- Фаза 3.
- Сначала Get Started, затем build best practices.

### GitHub Actions

URL: https://docs.github.com/en/actions

Роль: CI/CD.

Использовать:

- Фаза 3, 5, 9, 12.
- Workflows: lint/test, dbt build, Docker build, Terraform validate/plan.

## dbt and analytics engineering

### dbt docs

URL: https://docs.getdbt.com/

Роль: official reference.

Использовать:

- Фаза 5 и дальше.
- Особенно: models, sources, tests, snapshots, incremental models, docs.

### dbt Learn

URL: https://learn.getdbt.com/

Роль: guided training.

Использовать:

- Фаза 5.
- Пройти fundamentals, затем сразу перенести в Retail 360.

### Analytics Engineering Guide

URL: https://www.getdbt.com/analytics-engineering

Роль: mental model для BI-ready, tested, versioned transformation layer.

Использовать:

- Фаза 5 и P10.

## Orchestration

### Apache Airflow docs

URL: https://airflow.apache.org/docs/

Роль: official reference для DAGs, scheduling, backfills, TaskFlow, dynamic task mapping.

Использовать:

- Фаза 6.
- Возвращаться к docs при каждом behavior question.

### Astronomer Academy

URL: https://academy.astronomer.io/

Роль: practical Airflow training.

Использовать:

- Фаза 6, если выбрал Airflow.
- После lesson делать свой DAG variant.

### Dagster docs and University

URL: https://docs.dagster.io/

Роль: asset-based orchestration alternative.

Использовать:

- Фаза 6, если выбираешь Dagster руками или хочешь сравнить mental models.

## Storage, warehouse, lakehouse

### Apache Parquet docs

URL: https://parquet.apache.org/docs/

Роль: columnar file format reference.

Использовать:

- Фаза 4 и 7.
- Сравнить CSV vs Parquet по size/query speed.

### DuckDB docs

URL: https://duckdb.org/docs/

Роль: fast local analytics engine for Parquet/SQL.

Использовать:

- Фазы 0-5.
- Отлично подходит для local-first data engineering labs.

### BigQuery docs

URL: https://cloud.google.com/bigquery/docs/introduction

Роль: cloud warehouse option.

Использовать:

- Фаза 9, если выбираешь GCP.

### Snowflake docs

URL: https://docs.snowflake.com/

Роль: cloud warehouse option.

Использовать:

- Фаза 9, если выбираешь Snowflake.

### Databricks docs

URL: https://docs.databricks.com/

Роль: lakehouse/Spark platform option.

Использовать:

- Фаза 7/9, если хочешь Databricks path.

### Apache Iceberg docs

URL: https://iceberg.apache.org/docs/latest/

Роль: open table format for lakehouse.

Использовать:

- Фаза 7 as hands-on or conceptual lab.

### Delta Lake docs

URL: https://docs.delta.io/

Роль: lakehouse table format alternative.

Использовать:

- Фаза 7, especially if using Databricks or Spark local.

## Spark

### Apache Spark docs

URL: https://spark.apache.org/docs/latest/

Роль: official reference.

Использовать:

- Фаза 7 and 8.
- Focus: SQL/DataFrame guide, PySpark getting started, Structured Streaming.

### Databricks Academy

URL: https://www.databricks.com/learn/training/home

Роль: guided Spark/lakehouse training.

Использовать:

- Фаза 7, если хочешь structured external labs.

## Kafka and streaming

### Apache Kafka docs

URL: https://kafka.apache.org/documentation/

Роль: official reference.

Использовать:

- Фаза 8.
- Focus: intro, quickstart, use cases, concepts.

### Confluent Developer

URL: https://developer.confluent.io/

Роль: high-quality Kafka tutorials/courses.

Использовать:

- Фаза 8.
- Делать hands-on tutorials, затем повторять на Retail 360 events.

### Spark Structured Streaming docs

URL: https://spark.apache.org/docs/latest/streaming/index.html

Роль: streaming processing reference.

Использовать:

- Фаза 8.
- Особое внимание: windows, watermarks, checkpointing, output modes.

## Cloud and IaC

### Terraform docs

URL: https://developer.hashicorp.com/terraform

Роль: IaC foundation.

Использовать:

- Фаза 9.
- Learn: providers, variables, outputs, state, modules, plan/apply/destroy.

### AWS S3 docs

URL: https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html

Роль: object storage option.

Использовать:

- Фаза 9 if AWS path.

### Google Cloud Storage docs

URL: https://cloud.google.com/storage/docs/introduction

Роль: object storage option.

Использовать:

- Фаза 9 if GCP path.

### Azure Blob Storage docs

URL: https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-introduction

Роль: object storage option.

Использовать:

- Фаза 9 if Azure path.

## Data quality, observability, lineage

### dbt data tests

URL: https://docs.getdbt.com/docs/build/data-tests

Роль: baseline quality checks in transformation layer.

Использовать:

- Фаза 5 and 10.

### Great Expectations

URL: https://docs.greatexpectations.io/

Роль: data quality framework.

Использовать:

- Фаза 10.
- Использовать для suite/checkpoint style quality gates.

### Soda

URL: https://docs.soda.io/

Роль: data quality alternative.

Использовать:

- Фаза 10 conceptually or hands-on if preferred.

### OpenLineage

URL: https://openlineage.io/docs/

Роль: lineage standard.

Использовать:

- Фаза 10.
- Start conceptually, then optional Marquez/OpenLineage integration.

### OpenTelemetry

URL: https://opentelemetry.io/docs/

Роль: general observability concepts.

Использовать:

- Фаза 10 для logs/metrics/traces vocabulary.

## Public datasets

### NYC TLC Trip Record Data

URL: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

Роль: classic DE dataset for batch, partitioning, warehouse, Spark.

Использовать:

- Good for comparing with DE Zoomcamp.
- Не использовать как единственный final project, потому что слишком узнаваемый.

### BigQuery Public Datasets

URL: https://cloud.google.com/bigquery/public-data

Роль: cloud-scale public analytics data.

Использовать:

- Фаза 7/9 for warehouse and large SQL practice.

### GitHub Archive

URL: https://www.gharchive.org/

Роль: event-style public dataset.

Использовать:

- Фаза 8 streaming/lakehouse concepts, or batch event analytics.

### UCI Online Retail

URL: https://archive.ics.uci.edu/dataset/352/online+retail

Роль: small retail transactional dataset.

Использовать:

- Фаза 1-2 as seed dataset.
- Extend synthetically for richer Retail 360.

### OpenAQ

URL: https://docs.openaq.org/

Роль: API ingestion dataset.

Использовать:

- Фаза 2 for API pagination/rate limits.

## Learning science resources

### Retrieval practice

URL: https://www.retrievalpractice.org/

Роль: why active recall beats rereading.

Использовать:

- Для настройки weekly closed-book checks.

### Learning Scientists

URL: https://www.learningscientists.org/

Роль: evidence-based strategies: retrieval, spacing, interleaving, elaboration.

Использовать:

- Для reinforcement system.

### Backward Design / Understanding by Design

URL: https://cft.vanderbilt.edu/guides-sub-pages/understanding-by-design/

Роль: design course from outcomes backward.

Использовать:

- Для каждого проекта: сначала acceptance criteria, затем resources.

### Project-Based Learning

URL: https://www.pblworks.org/what-is-pbl

Роль: project-first course structure.

Использовать:

- Для превращения ресурсов в реальные projects, не lecture playlist.

## Как выбирать ресурс каждую неделю

Шаблон:

```text
Фаза:
Неделя:
Primary outcome:
Spine resource:
Official reference:
Practice resource:
Project deliverable:
Review method:
Cards to create:
```

Пример:

```text
Фаза: dbt
Неделя: 29
Primary outcome: staging + marts + tests
Spine resource: dbt Learn Fundamentals
Official reference: dbt docs on data tests and sources
Practice resource: Retail 360 dirty data
Project deliverable: dbt models with tests
Review method: AI senior analytics engineer review
Cards to create: ref/source/test/freshness/incremental differences
```
