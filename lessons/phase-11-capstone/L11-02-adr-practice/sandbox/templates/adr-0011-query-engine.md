# ADR-0011: Athena как primary query engine для analytics

## Status
Accepted — 2026-04-28

## Context

Из L11-01 (req #7) — главный query engine для self-service SQL и dbt transformations.
- **F3** Self-service SQL для analysts (без DE involvement).
- **F2** Lineage end-to-end (engine должен экспортить lineage).
- **NFR1** Freshness mart < 6h (engine должен не блокировать batch transform).
- **NFR3** Cost ceiling $4000/мес total.
- **NFR4** 3TB/мес новых данных.
- **C1** Команда 3 DE (managed services приоритет).
- **C7** Skill: SQL + Python (нет Scala/Java).

## Decision

Используем **AWS Athena (Engine v3) на Iceberg-таблицах** как primary query engine.
- dbt Athena adapter для transformations.
- Workgroup `retail360-prod` с `bytes_scanned_cutoff_per_query = 1GB` (защита от runaway costs).
- Result encryption SSE-S3.
- Partition projection где возможно (без crawler).
- Athena CLI + dbt deferred runs для CI.

## Consequences

### Positive
- **Pay-per-query**: при текущих 3TB scans/мес ≈ $400-500 (vs Snowflake $2500-3000 same volume).
- **No cluster ops**: serverless, нет idle costs, нет тиlling/sizing decisions.
- **Native AWS integration**: IAM, S3, Glue Catalog, OIDC из L09-06.
- **Iceberg-native**: использует ACID + schema evolution из ADR-0010.
- **Team skill match**: SQL-first, без Spark/Scala learning curve.

### Negative (acceptable)
- **Per-query cost predictability**: ad-hoc scan по неоптимизированному dataset = $$$. Защищаемся `bytes_scanned_cutoff` + partition projection + dbt-tests на queryable data layout.
- **Concurrency limits**: 25 concurrent queries default (request increase до 100+ при росте). 12 BI users из constraint OK на старте.
- **No materialized views with auto-refresh** (есть, но preview). Полагаемся на dbt incremental models в ADR-0010 + Iceberg.
- **Query cancellation cost**: scan уже оплачен даже если cancel.
- **Engine version lag**: Athena Engine v3 обновляется с задержкой vs upstream Spark/Trino.

### Neutral
- **Не подходит для streaming queries** (это ADR-0013).

## Alternatives considered

### Snowflake (rejected)
- Best-in-class data warehouse: zero-copy clone, time travel, semi-structured отлично, security mature.
- **Rejected because:** на 3TB/мес + 12 BI users credits ≈ $2500/мес минимум без dev/staging envs, что > 60% cost ceiling NFR3. Cloud-agnostic plus, но C2 = AWS-only снижает leverage. Vendor lock на Snowflake-specific SQL.

### Redshift (rejected)
- Mature, native AWS, лучше perf на predictable workloads с ra3 instances + RA3 managed storage.
- **Rejected because:** always-on cluster $$$ (~$1500/мес для ra3.xlplus), idle cost. Нужно sizing + maintenance windows. Athena = pay-only-when-used лучше для analytics-style intermittent traffic.

### Trino self-hosted (rejected)
- Open-source, более capable engine, fast.
- **Rejected because:** C1 (3 DE) — self-hosting Trino на K8s = full-time job. Athena = managed Trino-like (на Engine v3 actually based on Trino fork).

### Databricks SQL Warehouses (rejected)
- Photon engine fast, integration с Delta, semantic layer.
- **Rejected because:** ADR-0010 chose Iceberg, Databricks SQL best с Delta. Cost $$ comparable Snowflake. Cloud-agnostic, но конфликт с ADR-0010.

## Trigger to revisit

- **Cost**: Athena scan cost > $1500/мес в течение 3 мес → revisit (Snowflake может стать cost-equivalent на heavy workloads).
- **Concurrency**: Active concurrent queries > 80 (приближение к limit) → revisit либо bump limit либо move to Snowflake.
- **Latency**: p95 query latency > 30s в течение 2 мес → revisit (могут понадобиться warm cluster — Redshift Serverless / Snowflake).
- **Workload shift**: Появление heavy ad-hoc analytics от 50+ users (не SQL-savvy) → нужны materialized views + faster cold-start.

## Verification

| Metric | Target | Source | Frequency |
|---|---|---|---|
| Monthly Athena cost | < $500 | AWS Cost Explorer (tag retail360-analytics) | weekly |
| Query p95 latency | < 30s | Athena workgroup CloudWatch metrics | weekly |
| Bytes scanned per dbt model | < 5GB avg | Athena query history | per dbt run |
| Partition pruning effectiveness | scan reduction ≥ 90% vs full table | Athena scan size | per query |
| Failed queries due to scan limit | < 2/week | Workgroup `bytes_scanned_cutoff` violations | weekly |

## References
- ADR-0010 (Iceberg) — engine should support Iceberg natively.
- L11-01 architecture-matrix #7.
- F3, NFR1, NFR3, C1, C7 in `requirements.md`.
- L09-04 (Glue + Athena setup), L09-07 (cost guardrails).
