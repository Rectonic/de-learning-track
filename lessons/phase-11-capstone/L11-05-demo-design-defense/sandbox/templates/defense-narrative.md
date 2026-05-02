# Defense Narrative — Retail 360 (30 минут)

**Goal:** Structured story с timing per phase. Repeatable enough чтобы delivered the same way три раза подряд.
**Slides count:** 12-15 (1-2 sec/slide для walking phases, 30+ sec для ADR phase).
**Last rehearsed:** 2026-04-28.

---

## Phase 1 — Problem framing (5 минут)

### 1a. Domain (60s)

> "Retail 360 — unified analytics platform для retail company с 5 источниками данных:
> 1. Salesforce — customer profiles, support tickets.
> 2. Stripe — payments stream.
> 3. Postgres — operational orders DB (CDC).
> 4. Partners — daily CSV drops через S3.
> 5. Web/Mobile clickstream — Kafka.
>
> 4 consumer types: 25 internal analysts (Looker), 8 ML models (feature store), 50 marketing dashboards, exec board reports."

**Slide:** C4 L1 Context diagram.

### 1b. Functional requirements F1-F9 (90s)

> "Functional 9 — про источники, latency tiers, retention.
> - F1-F5: каждый источник — обещанный SLA latency (Stripe events <2 минуты, partners CSV <6 часов).
> - F6: GDPR right-to-erasure ≤24h.
> - F7-F9: dimensional model для Looker, feature store для ML, executive dashboards."

**Slide:** F-table из requirements.md, top-line.

### 1c. NFRs — measurable, tradeable (90s)

> "Non-functional 8:
> - **NFR1 Freshness:** 99.5% silver-tables ≤ 2× SLA latency.
> - **NFR2 Throughput:** 10M events/day, peak 5x на Black Friday.
> - **NFR3 Cost:** ≤ $4000/мес (board-approved cap).
> - **NFR4 Availability:** 99.9% query SLA на critical marts.
> - **NFR5 Recovery:** RTO 4h, RPO 15min.
> - NFR6-8: security, observability, compliance.
>
> NFR3 = constraint от CFO. Это driver of cheapest viable choice — не Snowflake, не Databricks."

**Slide:** NFR table с numbers.

### 1d. Constraints (60s)

> "Constraints 7 — не tradeable:
> - C1: AWS-only (existing org commitment).
> - C2: No SaaS warehouse (data sovereignty).
> - C3: Team size 2 DEs (no 24/7 oncall).
> - C4-C7: regulatory, internal tooling.
>
> C2+C3 — почему Athena над Snowflake. C3 — почему serverless preferences."

**Slide:** Constraints table.

---

## Phase 2 — Architecture overview (5 минут)

### 2a. C4 L1 → L2 walk (180s)

> "Зум-в от L1 (3 box) до L2 (8 containers):
> 1. **Ingestion layer:** Kafka MSK (streaming) + Airflow batch sources.
> 2. **Storage:** S3 + Iceberg V2 + Glue Catalog (medallion bronze/silver/gold).
> 3. **Compute:** Spark Structured Streaming (real-time) + EMR Serverless (batch) + dbt-on-Athena.
> 4. **Serving:** Athena (analyst queries) + Looker + ML feature store.
> 5. **Quality:** dbt tests + GE checkpoints + Marquez lineage.
> 6. **Operations:** Astronomer (dev) + MWAA (prod) + Secrets Manager + CloudWatch."

**Slide:** C4 L2 диаграмма с цветовой группировкой layers.

### 2b. Key data flows (120s)

> "Three end-to-end paths:
>
> **Path 1 — Streaming:** Stripe webhook → MSK Kafka → Spark Streaming (30s trigger) → silver.fct_payments → dbt mart → Looker.
> **Path 2 — Batch:** Salesforce nightly extract → S3 bronze → EMR Serverless cleanup → silver.dim_customers → dbt → mart.
> **Path 3 — CDC:** Postgres → DMS → S3 → Spark merge to Iceberg silver.fct_orders.
>
> Common: все три пути идут через одну silver layer."

**Slide:** Sequence diagram с цветовой кодировкой 3 paths.

---

## Phase 3 — 5 ADRs walk (10 минут, 2 минуты каждый)

### 3a. ADR-0010 Storage format (Iceberg vs Delta vs Hudi)

> **Context (30s):** "Нужно ACID transactions + schema evolution + cross-engine read (Athena + EMR + Trino future)."
> **Decision (15s):** "Iceberg V2 + Glue Catalog."
> **Why not (45s):** "Delta — Athena read-only без MERGE, блокирует 3/8 use cases. Hudi — operational complexity (continuous compaction service), у меня нет SRE offload."
> **Trigger (30s):** "Если AWS добавит native Delta MERGE в Athena ИЛИ Iceberg metadata cost > $200/мес — revisit."

**Slide:** Iceberg vs Delta vs Hudi comparison table.

### 3b. ADR-0011 Query engine (Athena vs Snowflake vs Trino)

> **Context (30s):** "Analyst queries (25 пользователей) + dbt batch SQL + ad-hoc data exploration. NFR3 cost cap $4000."
> **Decision (15s):** "Athena Engine v3 + bytes_scanned_cutoff_per_query=1GB."
> **Why not (45s):** "Snowflake — $5000+/мес для нашего volume; vendor lock; C2 violation. Redshift — нужен always-on cluster, idle cost. Trino — operational overhead self-host. Databricks SQL — too rich для наших needs, $$ premium."
> **Trigger (30s):** "Если ad-hoc query latency P95 > 60s или per-query bytes_scanned exceeded на 90% queries — revisit."

**Slide:** Per-query cost comparison.

### 3c. ADR-0012 Batch compute (EMR Serverless vs Glue vs Databricks)

> **Context (30s):** "Spark batch jobs для CDC merge, denormalization, ML feature engineering. ~12 jobs/day, varying size 5-200 GB."
> **Decision (15s):** "EMR Serverless с pre-warm pool=5 workers."
> **Why not (45s):** "Glue — Spark version lag, slower DPU startup для small jobs. EMR EC2 — managed cluster overhead, идле cost. Databricks — vendor lock + premium pricing. EKS Spark — operational burden too high для team-of-2."
> **Trigger (30s):** "Если pre-warm pool startup latency > 90s sustained ИЛИ AWS Glue 5.0 surpasses EMR Serverless по cost/runtime — revisit."

**Slide:** EMR Serverless cost model.

### 3d. ADR-0013 Stream engine (Spark Streaming vs Flink vs Kafka Streams)

> **Context (30s):** "Real-time enrichment Stripe + clickstream events с windowed aggregations. Latency target <2 минуты event-to-mart."
> **Decision (15s):** "Spark Structured Streaming + Trigger.ProcessingTime('30s') + watermark 10min."
> **Why not (45s):** "Flink — best-in-class но team has Spark expertise (3 years), не Flink (0). Operational learning curve too steep. Kafka Streams — Java-only ecosystem, no PySpark devs. Materialize — vendor + cost. Lambda architectures — двойная codebase complexity."
> **Trigger (30s):** "Если P99 event-to-mart latency > 5 минут устойчиво ИЛИ exactly-once semantics требуется (Spark не идеален) — revisit Flink."

**Slide:** Streaming engines comparison.

### 3e. ADR-0014 Orchestration (Astronomer vs MWAA vs Dagster)

> **Context (30s):** "Schedule daily/hourly DAGs для batch + dbt + GE. ~50 DAGs total. Need: dev environment, CI/CD, observability."
> **Decision (15s):** "Astronomer Cloud free (dev) + MWAA Small $360/мес (prod). Cosmos для dbt-as-tasks."
> **Why not (45s):** "Dagster — модерн но team familiar with Airflow patterns; switching cost 2 квартала learning. Pure MWAA — нет dev tier (cost $360/мес × 2 envs). Self-hosted Airflow на ECS — operational burden. Prefect — smaller community, fewer integrations."
> **Trigger (30s):** "Если MWAA выпустит free tier (unlikely) ИЛИ Dagster cloud cost ниже $200/мес для нашего volume — revisit."

**Slide:** Orchestration cost + ops comparison.

---

## Phase 4 — Cost & security (5 минут)

### 4a. Cost model (120s)

> "11 components, $2365 estimated + 30% buffer = $3075 cap. NFR3 limit $4000 — 23% margin.
> Top-3 cost drivers:
> - **Athena $850/мес** — driven by scan volume. Mitigation: bytes_scanned_cutoff per workgroup.
> - **MSK Kafka $520/мес** — fixed cost (m5.large × 3 brokers). Mitigation: рассмотреть Confluent Cloud Y2.
> - **S3 storage $380/мес** — driven by retention + Iceberg metadata.
>
> Unit economic: $0.0079/order. Snowflake equivalent estimated $0.020/order — **60% cheaper**."

**Slide:** cost-model.md table.

### 4b. Cost guardrails (60s)

> "Three layers of protection:
> 1. AWS Budgets 3-tier (50%/80%/100%) с email + Slack alerts.
> 2. Cost Anomaly Detection — auto-detects spikes >25%.
> 3. AWS Config required-tags rule — fail PR без owner/service tags."

**Slide:** Guardrails архитектура.

### 4c. Security STRIDE top-5 (60s)

> "Top-5 critical threats:
> 1. 🔴→🟢 **I (Info Disclosure)** Public S3 bucket leak → BPA + Config rule.
> 2. 🔴→🟢 **D (DoS)** Athena cost explosion → bytes_scanned_cutoff=1GB.
> 3. 🟡 **S (Spoofing)** Marquez API spoofing → API auth Y2 (acknowledged gap).
> 4. 🟡 **I** EMR job logs leak data → CI lint + dedicated bucket.
> 5. 🟡 **R (Repudiation)** MSK producer audit gaps → broker log retention review."

**Slide:** STRIDE table.

### 4d. GDPR + Data classification (60s)

> "4 classes: Public / Internal / Confidential / Restricted-PII. Retail 360 PII: email, phone, full_name, address, dob, last4 — все в Restricted с SSE-KMS dedicated CMK + column-level encryption.
>
> GDPR right-to-erasure runbook: 5 шагов, SLO 24h. Quarterly drill last week — 8 минут end-to-end."

**Slide:** Data classification matrix.

---

## Phase 5 — Q&A buffer (5 минут)

> "Open для questions. Подготовлены ответы на 30 типичных challenges (см. qa-prep.md). Категории: architecture, cost, security, quality, reliability."

**Strategy:**
- Если interviewer молчит — proactive: "хотите глубже на ADR? cost? security?"
- Если детальный вопрос вне prepared bank — calibrated confidence pattern.
- Watch time. На 28-минуте — gracefully wrap: "It seems we're near time, anything I should clarify?"

---

## Timing budget

| Phase | Budget | Tolerance | Recovery |
|---|---|---|---|
| 1 — Framing | 5 min | ±1 min | Skip 1d if running long |
| 2 — Overview | 5 min | ±30s | One diagram skip OK |
| 3 — ADRs | 10 min | strict (2 min/each) | Pre-bookmark slides |
| 4 — Cost+Sec | 5 min | ±1 min | GDPR demo optional |
| 5 — Q&A | 5 min | reserved | Full buffer |
| **Total** | **30 min** | ±2 min | 28-32 min acceptable |

## Rehearsal log

- 2026-04-22: First run — 38 minutes. Cut: redundant ADR alternatives. Now 33.
- 2026-04-25: Second run — 31 minutes. Cut: 2 slides Phase 1. Now 30.
- 2026-04-28: Third run — 29:45. Locked.
