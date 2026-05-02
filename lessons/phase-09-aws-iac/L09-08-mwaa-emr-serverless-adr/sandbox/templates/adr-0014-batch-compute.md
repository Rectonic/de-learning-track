# ADR-0014: Batch compute platform — Glue vs EMR Serverless vs EMR on EC2

## Status
Accepted — 2026-Q3 (review when data volume crosses 100 GB/day).

## Context
- Pipeline retail360 batch:
  - Daily: read raw JSON → parse → write Parquet silver (~5 GB/day in steady-state).
  - Weekly: aggregate silver → gold dim/fact (~1 GB).
  - Monthly: full reprocess для сверки.
- Iceberg как table format (см. L07-08, ADR-0010).
- Latest Spark 3.5+ нужен для Iceberg `OPTIMIZE` поведения.
- Бюджет ~$20/мес на compute.

## Decision
**EMR Serverless** для daily/weekly/monthly Spark jobs.

Triggered через Airflow (см. ADR-0013) → `EmrServerlessStartJobOperator`.

## Consequences
**Положительные**
- Latest Spark 3.5 — Iceberg хочет именно его.
- Pre-initialized capacity → cold start <30s.
- Pricing per vCPU + GB прозрачнее, чем DPU.
- Iceberg via `spark.sql.catalog.glue=...` без extra dependencies download.

**Отрицательные / риски**
- Catalog integration требует extra `spark.sql.catalog.glue` config (5 строк в SparkSession).
- Если application idle long — pre-initialized capacity тратит cost (~$1.50/час). Решение: использовать on-demand с warm-pool отключённым.

## Alternatives rejected

| Вариант | Reason rejected |
|---|---|
| Glue Jobs | Catalog integration native, но Spark version lag — Iceberg `OPTIMIZE` поведение хуже на старом Spark. |
| EMR on EC2 | Cluster management overhead неоправдан для 5 GB/day. |
| EKS Spark Operator | k8s expertise отсутствует, нет смысла на этом stage. |
| AWS Lambda | 15 min cap, 10 GB memory — не подойдёт для full reprocess. |
| Databricks | Outside AWS stack, $$$, lock-in. |

## Cost estimate
- 30 минут × 4 vCPU × 16 GB / day:
  - vCPU: 4 × 0.5h = 2 vCPU-hour × $0.052816 = **$0.106/day**
  - Memory: 16 × 0.5h = 8 GB-hour × $0.0057991 = **$0.046/day**
  - **Daily ≈ $0.15, monthly ≈ $4.50.**
- Vs Glue 4 DPU × 0.5h = 2 DPU-hour × $0.44 = **$0.88/day, $26/мес**. EMR Serverless дешевле в этом профиле.

## Trigger to revisit
- Daily volume > 100 GB → пересмотреть EMR on EC2 spot для cost.
- Streaming workloads появляются → возможно объединить через EMR Serverless streaming.
- Spark version в Glue догонит latest → Glue станет валидной альтернативой.

## Verification
- Spark job из L07-08 (Iceberg compaction) запущен на EMR Serverless через Airflow DAG.
- Cost Explorer за месяц показывает actual close to estimate.
