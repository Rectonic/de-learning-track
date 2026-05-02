# Course Map

Трек построен как 18-месячная программа. Для 12-месячной версии сжимай фазы 4, 10, 11 и capstone, но не убирай проекты, testing, data quality и review.

## Общая карта

| Фаза | Недели | Главный результат |
|---|---:|---|
| 0. Диагностика и engineering baseline | 1-2 | Воспроизводимый локальный проект |
| 1. Advanced SQL и data modeling | 3-8 | Warehouse mart с documented grain и EXPLAIN notes |
| 2. Python for Data Engineering | 9-16 | Идемпотентный ingestion CLI с тестами |
| 3. Docker, Git, CI, local platform | 17-20 | Проект запускается через Docker Compose и CI |
| 4. Batch ingestion и storage formats | 21-26 | Raw/bronze/silver/gold pipeline с Parquet |
| 5. dbt и analytics engineering | 27-34 | dbt project с tests, docs, lineage, incremental models |
| 6. Orchestration | 35-42 | Airflow/Dagster pipeline с retries, backfills, runbook |
| 7. Spark и lakehouse | 43-51 | Distributed batch job, performance notes, table format lab |
| 8. Kafka и streaming | 52-59 | Event pipeline с late/duplicate handling |
| 9. Cloud, IaC, security, cost | 60-66 | Minimal cloud deployment через Terraform |
| 10. Data quality, observability, governance | 67-72 | Quality gates, freshness, lineage, incident simulation |
| 11. Advanced capstone и system design | 73-78 | Production-like portfolio case и design defense |

## Фаза 0. Диагностика и engineering baseline

Срок: недели 1-2.

> [!info] Полные интерактивные уроки → [[00_LESSON_INDEX|lessons/]]
> Phase 00: [[L00-01-git-as-engineering-tool|L00-01]] · [[L00-02-python-env-and-pytest|L00-02]] · [[L00-03-duckdb-postgres-sandbox|L00-03]] · [[L00-04-makefile-justfile-discipline|L00-04]] · [[L00-05-readme-as-contract|L00-05]] · [[L00-06-secrets-and-config-hygiene|L00-06]] · [[L00-07-ai-code-review-loop|L00-07]]

### Outcomes

Ты умеешь:

- работать в terminal без паники;
- вести Git repo как инженерный проект;
- запускать Python tests;
- поднимать Postgres/DuckDB;
- писать README, который позволяет другому человеку запустить проект;
- отделять secrets/config/code/data.

### Основные ресурсы

- Git Book: version control fundamentals.
- Python official tutorial: environment, modules, files, errors.
- Docker Get Started: containers, images, Compose basics.
- PostgreSQL docs или DuckDB docs для локальной аналитической БД.

### Учебный процесс

1. Пройди минимум по Git, shell, Python env.
2. Создай `retail-360-data-platform`.
3. Загрузи маленький CSV.
4. Напиши `load_raw.py`, `transform.sql`, `test_smoke.py`.
5. Добавь `Makefile` или `justfile`.
6. Проведи AI review: reproducibility, secrets, paths, tests.

### Project

P0 из [[02_PROJECT_CATALOG]].

### Interactive material

- Debug lab: broken path, missing env var, failed test.
- Review lab: найди 10 проблем в плохом README.
- Retrieval: объясни разницу между script, package, module, CLI.

### Exit criteria

Clean clone -> setup -> test -> run работает без ручных объяснений.

## Фаза 1. Advanced SQL и data modeling

Срок: недели 3-8.

> [!info] Полные интерактивные уроки → [[00_LESSON_INDEX|lessons/]]
> Phase 01: [[L01-01-cte-and-readable-sql|L01-01]] · [[L01-02-window-functions-ranking|L01-02]] · [[L01-03-window-functions-running-totals|L01-03]] · [[L01-04-gaps-and-islands|L01-04]] · [[L01-05-kimball-grain-facts-dims|L01-05]] · [[L01-06-scd2-by-hand|L01-06]] · [[L01-07-explain-and-query-plan|L01-07]] · [[L01-08-indexes-btree-partial-composite|L01-08]] · [[L01-09-dedup-patterns|L01-09]] · [[L01-10-sql-mystery-revenue-mismatch|L01-10]]

### Outcomes

Ты умеешь:

- писать SQL с CTE, window functions, cohort/retention logic;
- проектировать star schema;
- определять grain таблиц;
- объяснять surrogate keys, SCD, facts/dimensions;
- читать `EXPLAIN`;
- оптимизировать запросы через indexes/partitions/materialization;
- документировать метрики.

### Основные ресурсы

- PostgreSQL docs: window functions, indexes, EXPLAIN.
- Mode SQL Tutorial или Practice Window Functions для drill.
- Kimball dimensional modeling как depth reading.
- Data Engineering Zoomcamp SQL/warehouse blocks как project spine, если нужен внешний темп.

### Учебный процесс

1. Каждый день 1 SQL drill без подсказок.
2. Раз в неделю один business question -> production SQL -> review.
3. На Retail 360 построй marts: revenue, retention, product performance, refunds, customer cohorts.
4. Для 3 медленных запросов сделай `EXPLAIN before/after`.
5. Создай metric catalog: definition, owner, grain, filters, exclusions.

### Project

P1 из [[02_PROJECT_CATALOG]].

### Interactive material

- Choose-the-index lab: дан workload, выбрать index strategy.
- Data modeling debate: facts vs dimensions vs wide table.
- SQL mystery: метрика в BI не сходится с finance report.

### Exit criteria

Есть 15 бизнес-вопросов, SQL-ответы, documented grain, constraints/tests, performance notes.

## Фаза 2. Python for Data Engineering

Срок: недели 9-16.

> Phase 02: [[L02-01-typing-pathlib-logging|L02-01]] · [[L02-02-idempotency-and-manifest|L02-02]] · [[L02-03-api-client-pagination-retries|L02-03]] · [[L02-04-structured-exceptions-retry-policy|L02-04]] · [[L02-05-tests-unit-integration-fixtures|L02-05]] · [[L02-06-bad-records-quarantine|L02-06]] · [[L02-07-csv-parquet-pyarrow|L02-07]] · [[L02-08-cli-typer|L02-08]] · [[L02-09-schema-drift-detection|L02-09]] · [[L02-10-synthetic-data-generator|L02-10]]

### Outcomes

Ты умеешь:

- писать ingestion code как maintainable software;
- использовать `pathlib`, `logging`, `typing`, exceptions;
- работать с REST API, pagination, rate limits, retries;
- сохранять raw immutable data;
- писать unit/integration tests;
- делать idempotent rerun;
- оформлять CLI.

### Основные ресурсы

- Python docs: tutorial, modules, errors, venv.
- PyPA packaging guide.
- pytest docs.
- Data Engineering Zoomcamp ingestion materials.
- Real-world API docs: Stripe test API, GitHub API, OpenAQ, NYC TLC files, synthetic Retail 360 generator.

### Учебный процесс

1. Напиши маленький API client без pandas.
2. Добавь pagination, retry/backoff, timeout.
3. Добавь manifest: source, run_id, checksum, row_count, extracted_at.
4. Пиши тест до фикса каждого найденного бага.
5. Каждую неделю делай code review по reliability checklist.

### Project

P2 из [[02_PROJECT_CATALOG]].

### Interactive material

- Endpoint returns 500 twice, then 200.
- Endpoint changes schema.
- Partial file downloaded.
- Duplicate records across pages.

### Exit criteria

Повторный запуск не дублирует данные, ошибки видны в логах, тесты покрывают happy path и failure path.

## Фаза 3. Docker, Git, CI, local platform

Срок: недели 17-20.

> Phase 03: [[L03-01-dockerfile-best-practices|L03-01]] · [[L03-02-docker-compose-app-postgres-minio|L03-02]] · [[L03-03-volumes-networks-ephemeral|L03-03]] · [[L03-04-github-actions-lint-test|L03-04]] · [[L03-05-github-actions-build-push|L03-05]] · [[L03-06-pre-commit-hooks|L03-06]] · [[L03-07-conventional-commits-changelog|L03-07]] · [[L03-08-secrets-image-scanning|L03-08]]

### Outcomes

Ты умеешь:

- писать Dockerfile;
- поднимать services через Compose;
- использовать volumes/networks;
- отделять local/dev/test config;
- запускать lint/tests в CI;
- оформлять PR и changelog.

### Основные ресурсы

- Docker build best practices.
- Docker Compose docs.
- GitHub Actions или GitLab CI official docs.
- Data Engineering Zoomcamp Docker/Terraform setup as reference.

### Учебный процесс

1. Оберни ingestion app в container.
2. Подними Postgres + MinIO + app в Compose.
3. Добавь `make test`, `make lint`, `make run`.
4. Добавь CI: lint -> tests -> build.
5. Проведи security review: secrets, image user, ports, volumes.

### Project

P0/P2 hardening.

### Interactive material

- Broken CI lab.
- Container cannot reach Postgres lab.
- Secret accidentally committed review.

### Exit criteria

Новый человек может запустить локальную платформу одной командой; CI проверяет PR.

## Фаза 4. Batch ingestion и storage formats

Срок: недели 21-26.

> Phase 04: [[L04-01-raw-immutable-zone-manifest|L04-01]] · [[L04-02-csv-parquet-orc-benchmark|L04-02]] · [[L04-03-compression-snappy-zstd-gzip|L04-03]] · [[L04-04-partitioning-by-date|L04-04]] · [[L04-05-anti-pattern-high-cardinality-partition|L04-05]] · [[L04-06-backfill-window-idempotent-overwrite|L04-06]] · [[L04-07-schema-evolution-parquet|L04-07]] · [[L04-08-duckdb-as-local-athena|L04-08]]

### Outcomes

Ты умеешь:

- различать full refresh, incremental load, backfill, replay;
- проектировать raw/bronze/silver/gold zones;
- хранить raw immutable;
- использовать Parquet, compression, partitioning;
- обрабатывать schema drift;
- проектировать dedup keys и watermarks.

### Основные ресурсы

- Parquet docs.
- DuckDB docs for local Parquet querying.
- Spark/PyArrow docs for Parquet IO.
- Data Engineering Zoomcamp batch pipeline modules.
- Fundamentals of Data Engineering chapters on data lifecycle and architecture.

### Учебный процесс

1. Сохраняй каждый source extract в raw zone с metadata.
2. Конвертируй raw -> Parquet bronze.
3. Делай silver normalization.
4. Делай gold marts или dbt-ready tables.
5. Проведи benchmark CSV vs Parquet.
6. Сломай schema и задокументируй recovery.

### Project

P6 частично, затем P3.

### Interactive material

- Late-arriving file.
- Duplicate daily extract.
- High-cardinality partition mistake.
- Schema drift incident.

### Exit criteria

Можно безопасно перезапустить диапазон дат, объяснить partition strategy и доказать row-count reconciliation.

## Фаза 5. dbt и analytics engineering

Срок: недели 27-34.

> Phase 05: [[L05-01-dbt-init-sources-staging|L05-01]] · [[L05-02-dbt-tests-docs-freshness|L05-02]] · [[L05-03-incremental-models|L05-03]] · [[L05-04-snapshots-and-scd2|L05-04]] · [[L05-05-macros-without-abuse|L05-05]] · [[L05-06-custom-tests|L05-06]] · [[L05-07-seeds-and-reference-data|L05-07]] · [[L05-08-exposures-semantic-layer|L05-08]] · [[L05-09-dbt-ci-slim|L05-09]] · [[L05-10-lineage-investigation|L05-10]]

### Outcomes

Ты умеешь:

- строить dbt layers: sources, staging, intermediate, marts;
- использовать `ref`, `source`, tests, snapshots, seeds, docs;
- делать incremental models;
- использовать macros без злоупотребления;
- документировать lineage и metric definitions;
- запускать `dbt build` в CI.

### Основные ресурсы

- dbt Learn: dbt Fundamentals.
- dbt docs: models, sources, tests, snapshots, incremental.
- dbt Best Practices guide.
- Analytics Engineering Guide by dbt Labs.

### Учебный процесс

1. Перенеси SQL marts из Фазы 1 в dbt.
2. Добавь source freshness.
3. Добавь tests: unique, not null, relationships, accepted values, custom tests.
4. Добавь snapshots для customers/products.
5. Добавь incremental model для events/orders.
6. Сгенерируй docs и проверь lineage.

### Project

P3 из [[02_PROJECT_CATALOG]].

### Interactive material

- Broken lineage investigation.
- Incremental model produced duplicates.
- Source freshness failed.
- Finance metric changed definition.

### Exit criteria

`dbt build` проходит, docs полезны, lineage объясним, метрики задокументированы.

## Фаза 6. Orchestration

Срок: недели 35-42.

> Phase 06: [[L06-01-airflow-astro-first-dag|L06-01]] · [[L06-02-taskflow-api|L06-02]] · [[L06-03-sensors-dataset-triggers|L06-03]] · [[L06-04-idempotent-retries-xcom|L06-04]] · [[L06-05-backfill-30-days|L06-05]] · [[L06-06-cosmos-dbt-in-airflow|L06-06]] · [[L06-07-dagster-assets|L06-07]] · [[L06-08-incident-dag-mid-failure|L06-08]]

### Choice

Выбери один orchestrator руками:

- Airflow, если хочешь классический task-based industry baseline.
- Dagster, если хочешь asset-based mental model.

Второй изучи концептуально.

### Outcomes

Ты умеешь:

- проектировать DAG/assets;
- задавать schedules, retries, sensors;
- делать backfills;
- отделять orchestration от business logic;
- читать logs;
- писать runbook;
- восстанавливаться после failed run.

### Основные ресурсы

- Apache Airflow docs: tutorials, TaskFlow, dynamic task mapping, backfill concepts.
- Astronomer Academy для практического Airflow.
- Dagster University/docs для asset-based альтернативы.

### Учебный процесс

1. Оберни ingestion -> validation -> dbt -> publish в DAG/assets.
2. Добавь retries с idempotent behavior.
3. Добавь backfill за 30 дней.
4. Добавь sensor или dataset trigger.
5. Проведи incident drill: failed upstream task, partial data, rerun.

### Project

P4 из [[02_PROJECT_CATALOG]].

### Interactive material

- DAG fails halfway.
- XCom misuse review.
- Backfill created duplicates.
- SLA miss and notification.

### Exit criteria

Pipeline можно дебажить по логам; rerun не портит данные; есть runbook.

## Фаза 7. Spark и lakehouse

Срок: недели 43-51.

> Phase 07: [[L07-01-pyspark-dataframe-baseline|L07-01]] · [[L07-02-spark-explain-plans|L07-02]] · [[L07-03-joins-shuffle-broadcast-sortmerge|L07-03]] · [[L07-04-skew-detection-salting|L07-04]] · [[L07-05-repartition-vs-coalesce|L07-05]] · [[L07-06-partition-pruning-lab|L07-06]] · [[L07-07-small-files-compaction|L07-07]] · [[L07-08-iceberg-on-minio|L07-08]] · [[L07-09-delta-lake-alternative|L07-09]] · [[L07-10-spark-vs-duckdb|L07-10]]

### Outcomes

Ты умеешь:

- понимать, когда Spark нужен, а когда нет;
- писать PySpark DataFrame/Spark SQL jobs;
- читать `explain`;
- объяснять shuffle, skew, partitioning, broadcast joins;
- работать с Parquet и table formats;
- делать compaction и partition pruning labs.

### Основные ресурсы

- Spark SQL/DataFrame docs.
- PySpark getting started.
- Spark Structured Streaming docs for later streaming bridge.
- Databricks Academy / Databricks docs for lakehouse concepts.
- Iceberg или Delta docs.
- Learning Spark as depth resource.

### Учебный процесс

1. Сгенерируй 10-100M synthetic rows или возьми большой public dataset.
2. Выполни job в pandas/DuckDB и Spark, сравни границы применимости.
3. Сделай join-heavy transformations.
4. Введи skew и исправь его.
5. Сравни CSV/Parquet.
6. Сделай Iceberg/Delta mini-lab.

### Project

P7 из [[02_PROJECT_CATALOG]].

### Interactive material

- Spark plan reading.
- Skewed join lab.
- Small files cleanup.
- Partition pruning challenge.

### Exit criteria

Есть performance note: что тормозило, что изменил, почему стало лучше, какие trade-offs.

## Фаза 8. Kafka и streaming

Срок: недели 52-59.

> Phase 08: [[L08-01-kafka-kraft-local|L08-01]] · [[L08-02-producer-keys-partitions|L08-02]] · [[L08-03-consumer-groups|L08-03]] · [[L08-04-schema-registry-avro|L08-04]] · [[L08-05-structured-streaming-basics|L08-05]] · [[L08-06-watermark-late-events|L08-06]] · [[L08-07-duplicate-handling-dlq|L08-07]] · [[L08-08-replay-offset-management|L08-08]]

### Outcomes

Ты умеешь:

- объяснять topics, partitions, offsets, consumer groups;
- писать producer/consumer;
- проектировать event schema;
- работать с duplicate/late/poison events;
- мониторить consumer lag;
- объяснять delivery semantics и limits of exactly-once.

### Основные ресурсы

- Apache Kafka Intro и Quickstart.
- Confluent Developer courses/tutorials.
- Kafka Connect docs для integration idea.
- Spark Structured Streaming docs.

### Учебный процесс

1. Создай event generator для Retail 360 web/mobile events.
2. Отправляй события в Kafka.
3. Пиши consumer или Spark Structured Streaming job.
4. Создай serving table: sessions, funnels, real-time revenue.
5. Добавь duplicate events, late events, poison messages.
6. Настрой DLQ и lag/freshness checks.

### Project

P8 из [[02_PROJECT_CATALOG]].

### Interactive material

- Partition key selection debate.
- Consumer lag incident.
- Replay from offset.
- Late event changes metric.

### Exit criteria

Pipeline выдерживает restart, duplicate и late data; replay story понятна.

## Фаза 9. Cloud, IaC, security, cost

Срок: недели 60-66.

> Phase 09: [[L09-01-aws-free-tier-setup|L09-01]] · [[L09-02-localstack-aws-mocks|L09-02]] · [[L09-03-terraform-s3-basics|L09-03]] · [[L09-04-terraform-glue-athena|L09-04]] · [[L09-05-iam-least-privilege|L09-05]] · [[L09-06-secrets-manager-github-oidc|L09-06]] · [[L09-07-s3-lifecycle-cost|L09-07]] · [[L09-08-mwaa-emr-serverless-adr|L09-08]]

### Choice

Выбери один cloud глубоко:

- GCP: BigQuery + GCS + Cloud Run/Composer/Dataflow options.
- AWS: S3 + Glue/Athena/Redshift + MWAA/EMR options.
- Azure: ADLS + Synapse/Fabric/Data Factory options.

Для аналитика часто проще начать с BigQuery/GCS или Snowflake + object storage.

### Outcomes

Ты умеешь:

- создавать bucket/dataset/schema через Terraform;
- понимать IAM least privilege;
- использовать secrets manager или CI secrets;
- оценивать cost до запуска;
- разделять local/dev/prod config;
- уничтожать ресурсы без leftover cost.

### Основные ресурсы

- Terraform intro/language tutorials.
- Cloud provider official docs: GCS/S3/Azure Blob, BigQuery/Snowflake/Databricks.
- GitHub Actions/GitLab CI docs.
- AWS/GCP/Azure cost calculator docs.

### Учебный процесс

1. Terraform создает storage + dataset/schema + service account.
2. CI запускает `terraform fmt`, `validate`, `plan`.
3. Pipeline публикует одну таблицу в cloud warehouse.
4. Добавь lifecycle policy и cost budget.
5. Проведи IAM review.

### Project

P12 из [[02_PROJECT_CATALOG]].

### Interactive material

- Bad IAM policy review.
- Terraform state drift.
- Cost explosion scenario.
- Secret leak prevention.

### Exit criteria

Infra воспроизводима, permissions объяснимы, cost понятен, cleanup проверен.

## Фаза 10. Data quality, observability, governance

Срок: недели 67-72.

> Phase 10: [[L10-01-quality-dimensions-severity|L10-01]] · [[L10-02-dbt-expectations-advanced|L10-02]] · [[L10-03-great-expectations-checkpoints|L10-03]] · [[L10-04-openlineage-marquez|L10-04]] · [[L10-05-freshness-volume-alerts|L10-05]] · [[L10-06-incident-simulation-postmortem|L10-06]]

### Outcomes

Ты умеешь:

- проектировать quality checks: completeness, freshness, uniqueness, validity, referential integrity;
- различать hard gate и soft alert;
- писать data contracts;
- отслеживать lineage;
- писать runbook и postmortem;
- строить actionable alerts;
- объяснять ownership и SLA/SLO.

### Основные ресурсы

- dbt data tests/freshness docs.
- Great Expectations docs или Soda docs.
- OpenLineage docs.
- OpenTelemetry docs для общих observability concepts.
- Google SRE materials для incident/postmortem mental model.

### Учебный процесс

1. Добавь quality gates перед publish.
2. Добавь bad records/quarantine table.
3. Добавь freshness/volume checks.
4. Добавь lineage integration или lineage documentation.
5. Симулируй incident и напиши postmortem.
6. Настрой dashboard: pipeline status, row counts, freshness, failed checks.

### Project

P11 из [[02_PROJECT_CATALOG]].

### Interactive material

- Null spike incident.
- Silent delay incident.
- Alert fatigue review.
- Breaking schema change negotiation.

### Exit criteria

У проекта есть SLO, alerts, runbook, postmortem, quality gates и понятная ownership model.

## Фаза 11. Advanced capstone и system design

Срок: недели 73-78.

> Phase 11: [[L11-01-requirements-architecture-matrix|L11-01]] · [[L11-02-adr-practice|L11-02]] · [[L11-03-cost-defense-aws|L11-03]] · [[L11-04-security-governance-review|L11-04]] · [[L11-05-demo-design-defense|L11-05]] · [[L11-06-mock-interview-round|L11-06]]

### Outcomes

Ты умеешь:

- собрать end-to-end architecture;
- объяснить batch vs streaming trade-offs;
- объяснить warehouse vs lakehouse trade-offs;
- показать backfill/replay/recovery strategy;
- защитить cost, security, data quality, observability;
- пройти mock interview на junior+/middle DE.

### Основные ресурсы

- Fundamentals of Data Engineering for lifecycle framing.
- Designing Data-Intensive Applications for reliability/distributed systems mental models.
- Cloud Well-Architected data/analytics materials.
- Existing project docs and official docs for chosen tools.

### Учебный процесс

1. Выбери final scenario: Retail 360, fintech transactions, marketplace, logistics, SaaS product analytics.
2. Напиши requirements: sources, latency, SLA, consumers, data quality, PII, cost.
3. Собери final platform.
4. Напиши ADRs по ключевым решениям.
5. Проведи 3 reviews: code, architecture, operations.
6. Запиши 10-minute demo и 30-minute design defense.

### Project

P13 из [[02_PROJECT_CATALOG]].

### Interactive material

- Architecture trade-off interview.
- Incident response simulation.
- Migration plan from local to cloud.
- Stakeholder asks for "real-time", defend or reject.

### Exit criteria

Capstone запускается, тестируется, документируется, мониторится и защищается как реальный data product.

## 12-месячное сжатие

Если нужен 12-месячный режим:

- Фаза 0: 1 неделя.
- Фаза 1: 4 недели.
- Фаза 2: 6 недель.
- Фаза 3: 3 недели.
- Фаза 4: 4 недели.
- Фаза 5: 6 недель.
- Фаза 6: 5 недель.
- Фаза 7: 5 недель.
- Фаза 8: 4 недели.
- Фаза 9: 4 недели.
- Фаза 10: 3 недели.
- Фаза 11: 7 недель.

Что нельзя выкидывать:

- tests;
- idempotency;
- backfill;
- data quality;
- documentation;
- AI/code review;
- final design defense.

Что можно сделать обзорно:

- второй orchestrator;
- deep Spark internals;
- Kubernetes;
- multiple clouds;
- advanced Kafka ops;
- policy-as-code.

