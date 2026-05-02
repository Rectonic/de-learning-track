# Cost Model — Retail 360 Data Platform

> Last updated: 2026-04-28
> Owner: DE Lead
> NFR3 budget cap: $4000/мес (set by CFO)

## Assumptions

- Region: `us-east-1` (cheapest для most services).
- Volume: 10M orders/день pic = 300M orders/мес.
- Storage growth: 3TB новых/мес, total 30TB на конец Y1.
- BI queries: 50k/мес.
- dbt runs: ~150 model runs/день × 30 = 4500 runs/мес.
- Stream events: 100M/мес peak (orders + clickstream).

## Component Breakdown

### Storage layer

| Resource | Type | Driver | Unit cost | Volume | $/мес |
|---|---|---|---|---|---|
| S3 Standard (raw + silver) | variable | GB-month | $0.023 | 25000 GB | $575 |
| S3 IA (gold archive) | variable | GB-month | $0.0125 | 5000 GB | $63 |
| S3 GET requests | variable | per 1000 | $0.0004 | 50M | $20 |
| S3 PUT requests | variable | per 1000 | $0.005 | 5M | $25 |
| **Subtotal** | | | | | **$683** |

> Optimization: S3 lifecycle 30d→IA, 90d→Glacier IR, 365d→Deep Archive (см. L09-07).

### Compute layer

| Resource | Type | Driver | Unit cost | Volume | $/мес |
|---|---|---|---|---|---|
| Athena scans | variable | per TB | $5 | 80 TB | $400 |
| EMR Serverless | variable | worker-hour | $0.052 | 1500 wh | $78 |
| EMR Serverless (streaming) | variable | worker-hour | $0.052 | 730 wh | $38 |
| **Subtotal** | | | | | **$516** |

> Athena buffer: `bytes_scanned_cutoff_per_query=1GB` блокирует runaway queries.

### Orchestration & messaging

| Resource | Type | Driver | Unit cost | Volume | $/мес |
|---|---|---|---|---|---|
| MWAA Small | fixed | per hour | $0.49 | 730 | $358 |
| MSK Serverless | mixed | base + ingress | $0.75/h + $0.10/GB | 730h + 1500 GB | $698 |
| **Subtotal** | | | | | **$1056** |

> MSK Serverless dominates! Если volume снизится — switch на provisioned MSK (~$200).

### Observability & meta

| Resource | Type | Driver | Unit cost | Volume | $/мес |
|---|---|---|---|---|---|
| Marquez VM (t3.medium) | fixed | per hour | $0.0416 | 730 | $30 |
| Marquez RDS (t3.micro) | fixed | per hour | $0.017 | 730 | $12 |
| CloudWatch Logs ingestion | variable | per GB | $0.50 | 20 GB | $10 |
| CloudWatch Logs storage | variable | per GB-month | $0.03 | 200 GB | $6 |
| **Subtotal** | | | | | **$58** |

### Networking & misc

| Resource | Type | Driver | Unit cost | Volume | $/мес |
|---|---|---|---|---|---|
| NAT Gateway | mixed | hour + GB | $0.045 + $0.045/GB | 730h + 200 GB | $42 |
| Secrets Manager | fixed | per secret | $0.40 | 12 | $5 |
| Data transfer cross-AZ | variable | per GB | $0.01 | 500 GB | $5 |
| **Subtotal** | | | | | **$52** |

### Tooling (non-AWS)

| Resource | Type | Driver | Unit cost | Volume | $/мес |
|---|---|---|---|---|---|
| Astronomer Cloud (dev) | free tier | — | $0 | — | $0 |
| GitHub Actions | included | — | $0 | — | $0 |
| **Subtotal** | | | | | **$0** |

### Total

| Section | Subtotal |
|---|---|
| Storage | $683 |
| Compute | $516 |
| Orchestration & messaging | $1056 |
| Observability | $58 |
| Networking & misc | $52 |
| Non-AWS tooling | $0 |
| **Estimated** | **$2365** |
| Buffer 30% | $710 |
| **Cap (defendable)** | **$3075** |

NFR3 cap = $4000. **Margin = 23%**.

## Unit economics

- **$ per order processed**: $2365 / 300M = **$0.0079 / order**.
- **$ per BI query**: $2365 / 50k = **$0.047 / query**.
- **$ per stream event**: $2365 / 100M = **$0.0000236 / event**.

Snowflake equivalent (estimate): $5500/мес для same workload.
- Snowflake $/order = $0.018, **2.3× our cost**.
- Defendable: "saved $3100/мес by choosing Athena+Iceberg per ADR-0011".

## Tagging policy

Required на every AWS resource:

```hcl
tags = {
  Project     = "retail360"
  Environment = "prod"  # or "dev", "staging"
  Component   = "ingestion"  # ingestion / transform / storage / orchestration / monitoring
  Owner       = "data-platform-team"
  CostCenter  = "engineering"
}
```

Cost Allocation Tags activated в AWS Billing console (~24h backfill).

## Cost canaries (watchlist)

| Canary | Risk | Current state | Mitigation |
|---|---|---|---|
| Athena unpartitioned scans | $50+ per query | OK (`bytes_scanned_cutoff=1GB`) | continue |
| MSK Serverless ingress | growing 30% YoY | $698/мес monitor | revisit MSK Provisioned at $1200 |
| NAT Gateway egress | unbounded | $42/мес OK | VPC endpoints для S3 already done |
| CloudWatch Logs forever | growing silently | $16/мес OK | lifecycle 30d → S3 IA |
| Iceberg snapshot retention | 2× storage if forever | 7-day retention OK | quarterly review |
| Forgotten EMR EC2 cluster | $200+/день | EMR Serverless → no risk | n/a |
