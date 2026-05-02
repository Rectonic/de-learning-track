# Capstone Requirements — Retail 360 Data Platform

> Живой документ. Каждое решение в `architecture-matrix.md` ссылается на номер требования.

## Stakeholders

- **Business:** Head of Analytics, CMO, CFO.
- **Consumers:** 12 BI users (Tableau), 3 data scientists, fraud team.
- **Producers:** Product (Postgres OLTP), Sales (Salesforce), Payments (Stripe), Partners (S3 CSVs), Web (Kafka clickstream).

## Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| F1 | Daily batch ingest 5 источников: Postgres, Salesforce, Stripe, S3 partners, Kafka clickstream | P0 |
| F2 | End-to-end column-level lineage от source до dashboard | P1 |
| F3 | Self-service SQL для analysts (без DE involvement) | P0 |
| F4 | Real-time fraud detection: orders события < 5 мин в DWH | P0 |
| F5 | Backfill 90 дней истории без manual touch более 1 команды | P1 |
| F6 | Schema-evolution friendly: source dropping/renaming columns не должно валить downstream | P1 |
| F7 | GDPR right-to-erasure: delete by user_id < 30 дней по запросу | P0 |
| F8 | Observability: alert на freshness/volume breach перед бизнесом | P1 |
| F9 | CI для всех transformations (dbt + Spark + Airflow) | P0 |

## Non-functional requirements (NFR)

| ID | Requirement | Target | Budget |
|---|---|---|---|
| NFR1 | Freshness mart layer | <6h в 99.5% | 3.6h downtime/мес error budget |
| NFR2 | Freshness fraud realtime | <5min в 99.9% | 43min downtime/мес |
| NFR3 | Cost ceiling | $4000/мес total cloud + tools | hard cap |
| NFR4 | Volume scale | 10M orders/день pic, 3TB новых данных/мес | grow 30%/год |
| NFR5 | Backfill duration | < 24h для 90 дней full | manual approval gate |
| NFR6 | Recovery time (RTO) | 4h для critical marts | |
| NFR7 | Data retention | hot 90 дней, cold 7 лет (compliance) | |
| NFR8 | PII detection | 100% PII columns tagged + masked в lower envs | |

## Constraints

| ID | Constraint | Reason |
|---|---|---|
| C1 | Команда: 3 DE, no dedicated DataOps | budget reality |
| C2 | Cloud: AWS-only | org-wide commitment |
| C3 | BI: Tableau (не меняем) | legacy investment $$ |
| C4 | CI/CD: GitHub Actions | org standard |
| C5 | OLTP Postgres: read replica доступен, master — no | OLTP team protection |
| C6 | Compliance: GDPR, SOC2 | legal |
| C7 | Skill set: Python, SQL, Spark; команда не знает Flink/Beam/Scala | training cost |

## Success criteria (capstone defense)

- 5 ADRs обоснованных конкретными requirements выше.
- C4 L1+L2 диаграммы.
- 10-минутная демо-презентация работающего pipeline (синтетика).
- Cost model с breakdown по компонентам в пределах NFR3.
- Security review: IAM, secrets, encryption.
- Postmortem template + 1 пример простого incident.

## Assumptions / Open questions

- Stripe webhook latency? — assumed ≤ 1 мин.
- Salesforce API rate limit? — assumed 1000 req/мин.
- Когда произойдёт re-evaluation (revisit triggers)? — раз в 6 мес или volume 10x.
- Может ли BI tool поменяться через 2 года? — да; учесть при выборе semantic layer.
