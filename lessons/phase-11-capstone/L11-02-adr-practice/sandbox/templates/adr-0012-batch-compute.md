# ADR-0012: EMR Serverless как primary batch compute

## Status
Accepted — 2026-04-28

## Context

L11-01 матрица req #8 — выбор для batch transformations (Spark) когда dbt + Athena недостаточно (heavy joins, ML feature engineering, custom logic).
- **F1** Daily ingest 5 источников + transformations.
- **F4** Real-time fraud (это ADR-0013, но stream может разделить cluster с batch).
- **NFR3** Cost ceiling $4000/мес total.
- **NFR4** 3TB/мес, peak 10M orders/день.
- **NFR5** Backfill 90 дней <24h.
- **C1** 3 DE.
- **C7** Spark expertise есть.
- **ADR-0010** требует engine с современной Iceberg поддержкой.

## Decision

Используем **AWS EMR Serverless** как primary batch compute.
- Application: Spark 3.5+ runtime, Iceberg 1.5 enabled.
- Capacity: pre-warmed pool 5 workers (cold-start mitigation), max 50 workers.
- Pricing model: pay per-second worker time, idle pool minimum.
- Job submit через Airflow `EmrServerlessOperator` (Airflow-managed orchestration).

## Consequences

### Positive
- **Latest Spark + Iceberg**: vendor-managed, current versions без manual upgrades.
- **Pay-per-job**: нет idle cluster cost, нет EC2-tilling decisions.
- **Auto-scaling**: до 50 workers per job, автоматически.
- **No cluster management**: C1 — managed-first приоритет.
- **Vendor-neutral spec**: Spark Job submit = standard, можно перенести на Glue / EMR EC2 если decision changes.
- **Cost predictability**: per-job billing → easier chargeback в monthly cost report.

### Negative (acceptable)
- **Cold-start latency**: 1-2 минуты pre-warm если pool 0 workers; работаем pool=5 (idle cost ~$50/мес).
- **No spot instances**: EMR Serverless не использует spot; EMR EC2 cheaper для tolerant workloads.
- **Logs не persistent autoposted**: configure CloudWatch sink manually, иначе ephemeral.
- **Лимит per-application** на concurrent jobs (можно увеличить, но per-AWS-account).

### Neutral
- **AWS-lock**: managed только в AWS. Acceptable per C2.

## Alternatives considered

### AWS Glue (rejected)
- Most managed Spark на AWS, integrates с Glue Catalog (наш choice).
- **Rejected because:** Glue lags Spark version (3.3 на 2026Q1, EMR Serverless 3.5+). Iceberg support менее complete. Pricing similar но slower iteration.

### EMR EC2 (rejected)
- Maximum control, spot instances для cost savings до 70%.
- **Rejected because:** C1 — cluster management (sizing, scaling rules, on-call) full-time job. Только если scale выходит за EMR Serverless capability (10TB+ jobs).

### Databricks (rejected)
- Best-in-class Spark perf (Photon), Delta-native.
- **Rejected because:** $$$ pricing, conflicts с ADR-0010 (Iceberg, не Delta). Vendor-lock concern.

### EKS + Spark Operator (rejected)
- Maximum portability, K8s-native.
- **Rejected because:** team C1 не имеет K8s production expertise. Spark на K8s — operations heavy без dedicated platform team.

### Lambda для small jobs (deferred)
- Лучше для < 5GB jobs.
- **Deferred:** не отдельный ADR, используем Lambda для маленьких ingestion jobs.

## Trigger to revisit

- **Cost**: EMR Serverless > $1000/мес в течение 3 мес → revisit (EMR EC2 + spot может быть 60% cheaper).
- **Job duration**: jobs > 6h regularly → может нужен dedicated cluster (EMR EC2).
- **Cold-start**: > 5 мин average при pool=5 → up pool size (cost) или switch к EMR EC2.
- **K8s adoption**: org-wide K8s commitment → revisit K8s + Spark Operator.

## Verification

| Metric | Target | Source | Frequency |
|---|---|---|---|
| Monthly EMR Serverless cost | < $800 | Cost Explorer tag | weekly |
| Job p95 duration | < 30 min | EMR application metrics | weekly |
| Cold-start latency p99 | < 90s (with pool) | Job start vs requested time | per job |
| Job success rate | > 99% | Airflow + EMR app logs | weekly |
| Worker utilization | > 60% during job | EMR metrics | weekly |

## References
- ADR-0010 (Iceberg requires modern Spark).
- L11-01 architecture-matrix #8.
- L09-08 (MWAA vs EMR Serverless ADR — pre-decision).
- F1, F4, NFR3, NFR4, NFR5 in `requirements.md`.
