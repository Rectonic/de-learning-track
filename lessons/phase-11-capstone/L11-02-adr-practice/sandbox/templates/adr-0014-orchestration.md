# ADR-0014: Astronomer Cloud (dev) + AWS MWAA (prod) для orchestration

## Status
Accepted — 2026-04-28

## Context

L11-01 матрица req #11 — orchestration platform для batch ingest, dbt runs, EMR jobs.
- **F1** Daily batch ingest 5 источников.
- **F5** Backfill 90 дней <24h без manual touch.
- **F8** Observability: alerts на freshness/volume.
- **NFR1** Mart freshness < 6h в 99.5%.
- **NFR3** Cost ceiling $4000/мес.
- **C1** 3 DE — managed-first.
- **C4** GitHub Actions CI/CD.

## Decision

Используем **Astronomer Cloud Hosted (free tier dev)** для разработки и **AWS MWAA** для production.
- **Dev/staging**: Astronomer free tier — 1 deployment, до 50 task runs/час.
- **Prod**: MWAA Small environment ($0.49/h ≈ $360/мес), Airflow 2.9+.
- DAG-as-code в repo `airflow/dags/`, deploy через GitHub Actions (см. L09-06 OIDC).
- DAG framework: TaskFlow API (см. L06-02), Cosmos для dbt (L06-06).
- Lineage: OpenLineage Airflow provider (L10-04).

## Consequences

### Positive
- **Dev велоtest без production cost**: Astronomer free tier для PR previews.
- **Prod managed**: MWAA scales auto, AWS-native (IAM, VPC, S3 logs).
- **Standard orchestrator**: Airflow знает рынок, hire/share-able.
- **Cosmos integration**: dbt models как individual tasks (per-model retry, per-model lineage).
- **OpenLineage out-of-box**: airflow provider emits events.
- **Backfill UX**: Airflow `backfill` CLI + `dag_run.conf` — F5 без separate scripts.

### Negative (acceptable)
- **Cost**: MWAA Small $360/мес always-on (vs Astronomer Hosted $300/мес для prod-grade). Acceptable per NFR3.
- **MWAA upgrade lag**: AWS lags Airflow upstream releases by 2-4 мес.
- **MWAA networking complexity**: VPC/subnet/SG требуется properly setup (Terraform).
- **Two environments to manage** (dev = Astronomer, prod = MWAA): drift risk если конфиги расходятся.
- **Astronomer free tier limits**: 1 deployment, не подходит для multi-env (test + integration). Acceptable для small team.

### Neutral
- **Lock-in airflow**: переезд на Dagster/Prefect = переписывание DAGs. ADR не считает это негативным — Airflow стандарт de-facto.

## Alternatives considered

### MWAA only (rejected)
- One platform, no drift between dev and prod.
- **Rejected because:** dev environment $360/мес × N developers = bad. Free tier для experiments + Astronomer free Hosted = $0 dev.

### Astronomer Cloud only (Hosted, rejected for prod)
- Beautiful DX, latest Airflow, deploy via Astro CLI.
- **Rejected because для prod:** $300/мес minimum (Hobby tier), но мы хотим larger Worker и Schedulers — pricing climbs $700+/мес. MWAA Small $360 + AWS-native integration лучше match.

### Self-hosted Airflow (rejected)
- Full control, cheaper compute.
- **Rejected because:** C1 (3 DE) — Airflow ops (DB management, scheduler health, workers scaling) = full-time job.

### Dagster Cloud (rejected)
- Better assets/data lineage model, типизированные ins/outs.
- **Rejected because:** team know Airflow (L06), не Dagster. Dagster hire pool smaller. Asset model — interesting но learning curve. Revisit Y2.

### Prefect Cloud (rejected)
- Modern Python-native flows, dynamic DAGs.
- **Rejected because:** less production maturity compared Airflow для DE workloads. Smaller integrations ecosystem.

### Step Functions (rejected)
- Truly serverless, pay-per-execution.
- **Rejected because:** не data-engineering native (нет DAG visualization for analytical workflows, нет dbt integration), JSON-based не versionable как Python.

## Trigger to revisit

- **Cost**: MWAA + Astronomer combined > $700/мес → revisit (Astronomer Hosted prod может стать competitive).
- **Reliability**: MWAA SLA breach > 2× в год → revisit (move prod к Astronomer).
- **Asset complexity**: > 200 assets с complex dependencies → revisit Dagster (asset-first lineage).
- **Team size**: hire 5+ DE → self-host может стать viable.
- **AWS feature lag**: MWAA Airflow > 6 мес behind upstream → revisit Astronomer.

## Verification

| Metric | Target | Source | Frequency |
|---|---|---|---|
| Prod uptime (MWAA SLA) | 99.9% | AWS Health Dashboard | monthly |
| DAG run success rate | > 99% | Airflow metrics | weekly |
| DAG p95 duration | < 30 min for daily | Airflow execution logs | weekly |
| Mart freshness via Airflow sensor | < 6h в 99.5% | Custom OpenLineage metrics | daily |
| Monthly orchestration cost | < $400 | Cost Explorer + Astronomer billing | monthly |
| Backfill 90d completion | < 24h | DAG backfill duration metric | quarterly drill |

## References
- L06-01 (Airflow Astro CLI), L06-06 (Cosmos), L06-08 (incident drill).
- L10-04 (OpenLineage in Airflow).
- L09-08 (MWAA vs EMR Serverless ADR — informed this decision).
- L11-01 architecture-matrix #11.
- F1, F5, F8, NFR1, NFR3, C1 in `requirements.md`.
