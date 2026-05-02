# Architecture Decision Matrix — Retail 360

> Каждая строка: requirement → options → choice → trade-off → ADR? (✓ если глубокий разбор).

## Ingest layer

| # | Req | Options | Choice | Trade-off | ADR |
|---|---|---|---|---|---|
| 1 | F1 batch ingest custom | Custom Python / Airbyte / Fivetran | Custom Python для CRM, Airbyte OSS для Stripe | $0 vs Fivetran $1500/мес; +op burden | |
| 2 | F1 stream ingest | Kafka MSK / Kinesis / Confluent Cloud | MSK Serverless | Kinesis дешевле малым, MSK = ecosystem compat | |
| 3 | F4 CDC из Postgres | Debezium / DMS / pg_logical | Debezium на MSK Connect | DMS managed но dialect-locked, Debezium open | |

## Storage layer

| # | Req | Options | Choice | Trade-off | ADR |
|---|---|---|---|---|---|
| 4 | F1+NFR4 raw zone | S3 / Snowflake stage / RDS | S3 + parquet partitioned by date | Cheapest, query layer separately | |
| 5 | F6+F7 silver/gold | Iceberg / Delta / Parquet only | Iceberg | DELETE/MERGE для GDPR + schema evol | ✓ ADR-0010 |
| 6 | NFR7 lifecycle | Custom scripts / S3 lifecycle | S3 lifecycle policies | Decl, no code | |

## Compute layer

| # | Req | Options | Choice | Trade-off | ADR |
|---|---|---|---|---|---|
| 7 | F3+NFR3 ad-hoc SQL | Athena / Trino / Redshift / Snowflake | Athena+Iceberg | Pay-per-query vs always-on cluster; cheaper at our scale | ✓ ADR-0011 |
| 8 | F1 batch transform | Glue / EMR Serverless / Databricks | EMR Serverless | Latest Spark + Iceberg vendor-neutral | ✓ ADR-0012 |
| 9 | F4 stream transform | Spark Streaming / Flink / Kafka Streams | Spark Streaming на EMR Serverless | Flink более capable но team skill (C7) | ✓ ADR-0013 |
| 10 | F2 dbt-style transform | dbt-core / SQLMesh / dbt-cloud | dbt-core (Athena adapter) | dbt cloud $$$, SQLMesh moindre adoption | |

## Orchestration

| # | Req | Options | Choice | Trade-off | ADR |
|---|---|---|---|---|---|
| 11 | F1+F5 scheduling | Airflow self-host / MWAA / Astronomer / Dagster | Astronomer Cloud free tier (dev), MWAA (prod) | C1 small team — managed обязательно | ✓ ADR-0014 |
| 12 | F5 backfill UX | Airflow params + dbt vars / отдельные scripts | Airflow params + idempotent dbt | Один интерфейс | |

## Quality / Observability

| # | Req | Options | Choice | Trade-off | ADR |
|---|---|---|---|---|---|
| 13 | F8 dq на ingest | GE / Soda / dbt-expectations | GE на bronze + dbt-expectations на silver/gold | GE + dbt = layered defence | |
| 14 | F2 lineage backend | Marquez / DataHub / OpenMetadata | Marquez first | DataHub setup 6+ мес; revisit Y2 | |
| 15 | F8 alerting | PagerDuty + Slack / Opsgenie / Pagerduty only | PagerDuty (P0/P1) + Slack (P2/P3) | См. L10-05 routing | |
| 16 | F8 monitoring | Grafana / Datadog / CloudWatch | CloudWatch + Grafana free | Datadog $$$, CloudWatch already in AWS | |

## Security / Governance

| # | Req | Options | Choice | Trade-off | ADR |
|---|---|---|---|---|---|
| 17 | C2+C6 secrets | AWS Secrets Manager / Parameter Store / Vault | Secrets Manager (DB creds), SSM (config) | См. L09-06 | |
| 18 | C2+C6 IAM | Per-team / per-job / single role | Per-job least privilege | См. L09-05 | |
| 19 | C4 CI auth to AWS | Long-lived keys / OIDC / role assumption | GitHub OIDC | См. L09-06 | |
| 20 | NFR8 PII detection | Manual tags / Glue DataBrew / OpenMetadata | Glue DataBrew + manual review Y1 | Не enterprise tool initially | |
| 21 | F7 GDPR delete | Hash pseudonym / Iceberg DELETE / hard delete on backup | Iceberg DELETE + retention policy | Backup challenge — 30d acceptable | |

## Cost / Reliability

| # | Req | Options | Choice | Trade-off | ADR |
|---|---|---|---|---|---|
| 22 | NFR3 cost guardrail | Tags-only / Budgets / cost-explorer alerts | AWS Budgets + per-tag alarms | Tag-discipline crucial | |
| 23 | NFR6 backup | Full S3 replication / cross-region versioning | Cross-region replication для critical | Cost-optimized: только marts | |

## Decisions to deepen as ADRs

1. **ADR-0010** Storage format: Iceberg over Delta over Parquet-only.
2. **ADR-0011** Query engine: Athena over Snowflake/Redshift.
3. **ADR-0012** Batch compute: EMR Serverless over Glue/Databricks.
4. **ADR-0013** Stream compute: Spark Streaming over Flink.
5. **ADR-0014** Orchestration: Astronomer Cloud + MWAA over self-host.
