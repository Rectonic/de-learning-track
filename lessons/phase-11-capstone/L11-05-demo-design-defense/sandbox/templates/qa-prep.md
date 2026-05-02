# Q&A Prep — 30 типичных challenges

> Подготовленные ответы на самые вероятные вопросы. **Не зубрить.** Запомнить структуру и trade-off — детали can vary.

---

## Architecture (10)

### 1. Зачем Iceberg а не Delta?

> Iceberg для cross-engine read (Athena + EMR + Trino future). Delta optimized для Databricks runtime — Athena поддерживает только read-only без MERGE. Это блокировало бы 3/8 use cases. Если Athena добавит native Delta MERGE — revisit (ADR-0010 trigger).

### 2. Почему Athena а не Snowflake?

> NFR3 cost cap $4000/мес. Snowflake estimated $5000+ для нашего volume + vendor lock + C2 (data sovereignty). Athena pay-per-query model fits sporadic analyst usage (25 users × 200 queries/day average). Если query volume scales 10x — revisit Snowflake economics.

### 3. Как выглядит CDC из Postgres?

> AWS DMS: source Postgres logical replication → S3 in CDC format (op, before, after, ts). Spark batch (hourly) reads CDC files → MERGE INTO Iceberg silver.fct_orders. Idempotent: replaying the same CDC file produces same state. Watermark: process events with `op_ts > last_processed_ts`.

### 4. Что в bronze, silver, gold?

> **Bronze:** raw ingested data, immutable, source schema preserved (Stripe events as JSON, Salesforce extracts). **Silver:** cleansed + deduped + conformed (silver.fct_payments — typed, validated, dbt-staged). **Gold:** business-ready marts (gold.mart_revenue_daily — pre-aggregated). Naming: layer.entity_type_name.

### 5. Почему dbt а не direct SQL?

> Three reasons: (1) **Lineage** — `ref()` builds graph automatically. (2) **Tests** — schema.yml gates failures pre-deploy. (3) **Documentation** — auto-gen docs site. Direct SQL = no lineage, no tests, no docs. dbt incremental + snapshots — production-grade без custom code.

### 6. Idempotency — где вы её applied?

> Three layers: (1) **Ingestion:** manifest.json tracks processed file hashes — re-run skips done files. (2) **dbt incremental:** `unique_key` ensures MERGE behavior. (3) **Spark Streaming:** Iceberg ACID guarantees deletes-on-replay. Test: replay last 24h — golden table identical pre/post.

### 7. Schema evolution — как handle?

> Iceberg native schema evolution: ADD COLUMN, DROP, RENAME — all metadata-only operations. dbt schema.yml caught drift in CI (test fails on missing column). Slack alert если bronze schema drifts от source. Fallback: backwards-compat read с DEFAULT NULL для missing columns.

### 8. Что в backfill 90 дней?

> Backfill scenario: re-process Salesforce data after schema bug. Process: (1) Set runtime config `--vars 'backfill_start: 2025-12-01'`. (2) dbt incremental detects out-of-range data, falls back to full refresh для affected partitions. (3) Compute estimate: 90d × 10M events/d × $0.0079/order = ~$71. (4) Quarterly drill доказывает RTO 4h.

### 9. Lineage — вы emit или receive?

> Both. **Emit** через OpenLineage from: Airflow tasks (auto-instrumented через openlineage-airflow), dbt-ol wrapper (parses run_results.json), Spark (openlineage-spark listener). **Receive** в Marquez backend (postgres + API + Web UI). Used для: GDPR investigations, impact analysis ("если breaks bronze.users — что downstream"), MTTM reduction.

### 10. Lakehouse vs warehouse vs data lake?

> **Data lake:** raw files в S3, no schema enforcement, no ACID, cheap. **Data warehouse:** structured tables, ACID, expensive, vendor-locked (Snowflake). **Lakehouse:** S3 + table format (Iceberg/Delta) + cataloging (Glue) — combines lake economics с warehouse semantics. Retail 360 = lakehouse.

---

## Cost (5)

### 11. Почему $2300?

> Bottom-up estimate per component (см. cost-model.md): Athena $850 + MSK $520 + S3 $380 + EMR Serverless $250 + MWAA $360 + остальные $210. Plus 30% buffer = $3075 cap. NFR3 limit $4000 — 23% margin для unexpected growth.

### 12. Top-3 cost drivers?

> (1) Athena $850 — variable, scales with query volume. (2) MSK $520 — fixed, 3 brokers m5.large. (3) S3 $380 — driven by retention + Iceberg metadata files. Together = 76% of bill. Optimization focus: query tuning + lifecycle policies.

### 13. Где можно срезать $500?

> Three options: (1) Migrate MSK Kafka → Confluent Cloud free tier (saves $400 fixed но vendor lock). (2) Athena bytes_scanned_cutoff aggressive 500MB (saves ~$200 но caps queries). (3) S3 lifecycle: bronze → IA после 30 days, Glacier после 90 (saves ~$150). Recommendation: (3) лучший trade-off.

### 14. Snowflake equivalent?

> Snowflake-X-Small × 16h/day × 30 days × $2/credit-hour = ~$960 base + storage $400 + serverless tasks $300 + premium feature costs = **$5000-6500/мес**. Plus C2 violation (data sovereignty), vendor lock. Athena = 60% cheaper для current scale.

### 15. Cost canaries?

> Five tracked: (1) Athena bytes scanned per workgroup (alert >1TB/day). (2) NAT Gateway transfer (alert >$50/day). (3) CloudWatch logs ingestion (alert >100GB/day). (4) S3 versioning explosion (alert if non-current versions > 2x current). (5) EMR forgotten clusters (alert if cluster age >24h без активности).

---

## Security (5)

### 16. STRIDE — top threat?

> 🔴 Information Disclosure via public S3 bucket leak. Mitigation: Block Public Access at account + bucket level + AWS Config rule `s3-bucket-public-read-prohibited`. Validated quarterly. Если кто-то bypasses BPA через bucket policy — Config alert + remediation.

### 17. PII — как identify?

> Three sources: (1) Manual classification в data-classification.md per-column. (2) dbt schema.yml `meta.contains_pii: true|false` requires в PR review. (3) Y2 plan: AWS Macie automated S3 scanning для unknown PII. PII column registry: email, phone, full_name, address, dob, last4 (card).

### 18. GDPR erasure timeline?

> SLO **<24h**. Legal cap **30 days** (GDPR Art. 17). Last quarterly drill: 8 минут script execution + 12 минут total (incl. ticket creation, verification, certificate). Workflow: identify (lineage query) → execute (Iceberg DELETE) → verify (re-query 0 rows) → audit log → respond с certificate.

### 19. CI runner compromise?

> Defenses: (1) GitHub Actions OIDC trust policy filter `sub` to specific branches (`refs/heads/main`). (2) No long-lived keys — short-lived sessions. (3) CODEOWNERS на `.github/workflows/` requires DE+Security review. (4) Pin reusable workflows к specific SHA. (5) Secret scanning + add-mask directive.

### 20. Public bucket leak — defenses?

> Layered: (1) Account-level Block Public Access. (2) Bucket-level BPA (defense-in-depth). (3) Bucket policy denies public via condition. (4) AWS Config rule `s3-bucket-public-read-prohibited` — fails compliance check. (5) Quarterly bucket audit. Если все 5 byp ass — incident response в action.

---

## Quality (5)

### 21. Тесты на каком слое?

> Three layers: (1) **Source:** dbt source freshness + custom uniqueness. (2) **Silver:** schema tests (not_null, unique, accepted_values) + dbt-expectations advanced (regex, ranges). (3) **Gold:** business logic tests (revenue ≥ 0, sum reconciliation cross-mart). GE checkpoints для critical pre-mart datasets.

### 22. Freshness vs volume — что важнее?

> Depends on use case. **Freshness P0** для exec dashboards (board sees stale data = trust issue). **Volume P0** для ML training (missing 5% data → biased model). Retail 360: freshness P0 на mart_revenue_daily (90min SLO), volume P1 на bronze.clickstream (3-sigma anomaly detection).

### 23. Alert fatigue — как избежать?

> Five tactics: (1) Routing tiers P0/P1/P2/P3 — only P0 в PagerDuty oncall. (2) Grouping в Alertmanager (group_by table_name). (3) Inhibit rules (suppress downstream если upstream firing). (4) Hysteresis (3 consecutive failures before fire). (5) FP-postmortem — после false positive, reduce sensitivity или delete rule. Tracking: alerts/oncall-shift metric.

### 24. Postmortem — у вас была?

> Yes — пример NULL-spike inferon в bronze.users (см. null-spike-postmortem.md). Detection MTTD 4 минуты (Slack alert), Mitigation MTTM 22 минуты (rolled back Salesforce sync DAG), Resolution MTTR 6 часов (root cause: schema change в Salesforce без notification, fixed via contract test). 6 action items, 5/6 closed.

### 25. SLO — error budget?

> NFR1 freshness SLO 99.5% → error budget 0.5% × 30 days = ~3.6 hours/month. Если burn rate > 1% in 1h → alert oncall. Last quarter: burned 1.2% — well under. SLO breach в quarter triggers freeze on non-essential changes до budget restored.

---

## Reliability (5)

### 26. Single-AZ vs multi-AZ?

> Multi-AZ для critical tier: MSK 3 brokers across 3 AZs (NFR4 99.9% query SLA). Single-AZ acceptable для Marquez (RDS single-AZ — RTO 30 min on AZ failure, fits NFR5 4h). Cost saving on Marquez: ~$60/мес. Trade-off documented в ADR-comments.

### 27. Backfill RTO?

> NFR5 RTO 4h. Quarterly backfill drill: 90 days × 10M events = 900M events. EMR Serverless с 50 workers parallelism = ~3.5 hours для full silver rebuild. Last drill 2026-Q1: 3:42:00 — under SLO. Если data > 180 days → orchestrate parallel partition processing.

### 28. Что если MWAA упал?

> AWS-managed: MWAA SLA 99.9%. RTO ~30 minutes для self-recovery. During outage: (1) PagerDuty alert на oncall. (2) Critical DAGs (P0) — failover to ad-hoc EMR Serverless run via runbook. (3) P1+ DAGs — wait for MWAA recovery, accept SLA buffer. (4) Postmortem если outage > 1h.

### 29. Stream lag — как track?

> Spark Structured Streaming metrics: `inputRowsPerSecond`, `processedRowsPerSecond`, `batchDuration`. Lag = (current_time - latest_event_time). Tracked в CloudWatch + alerts: P1 если lag > 5 min sustained 10 min, P0 если lag > 15 min. Recovery: scale-out workers, throttle producer if upstream issue.

### 30. Disaster recovery?

> Three scenarios: (1) **AZ failure** — multi-AZ MSK + S3 cross-AZ replication, RTO ~30min. (2) **Region failure** — S3 Cross-Region Replication to us-west-2 (cold backup), RTO 4h. (3) **Data corruption** — Iceberg time-travel rollback (snapshots retained 14 days), RTO 1h. Quarterly DR drill rotates between scenarios.

---

## Recovery script: если вопрос вне bank

**Calibrated confidence pattern:**
1. Acknowledge gap: "Не помню точную деталь."
2. State approach: "Approach к investigation: documentation lookup или test query."
3. Provide context: "В моём ADR-X это feature, не critical в production."
4. Optional: invite collaboration: "Если важно для разговора — могу быстро check."

**Что делать НЕ нужно:**
- ❌ Тянуть guess: "думаю что это работает так..."
- ❌ Halucinate API names: "это `partition_projection.range_pattern`..." (если не уверен).
- ❌ Долго stalling: тишина > 5 секунд = stress signal.
- ❌ "Я этого не учил" — passive defeat.
