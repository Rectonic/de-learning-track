# Demo Script — Retail 360 (10 минут)

**Goal:** Live walk от webhook до dashboard, показывая что система работает end-to-end.
**Recorded:** `recordings/demo-v1.mp4` (push to Drive, gitignored).
**Last rehearsed:** 2026-04-28.

---

## 0:00–0:30 — Hook

> "Я строю **Retail 360** — аналитика на 5 источниках (Salesforce, Stripe, Postgres CDC, partners CSV, clickstream). 10M событий/день. $2300/мес AWS-счёт. 99.5% freshness SLO. Покажу live: от webhook до Looker dashboard за 10 минут."

**Screen:** одно окно с архитектурой C4 L1 (Excalidraw), **2 секунды** только.

**Action:** через 5 секунд после hook — переключиться на терминал. Hook = audio-only setup, не на slide.

---

## 0:30–2:30 — End-to-end данные путь

**Сцена 1: Inject event (30s)**
```bash
# Терминал 1
python sandbox/inject_stripe_webhook.py --event payment_intent.succeeded
```
Voice: "Симулирую Stripe webhook — payment.succeeded для user-12345 на $42.50."

**Сцена 2: Kafka topic (20s)**
```bash
# Терминал 2 (kafka-ui в браузере)
# Открыть topic stripe.events → последний message
```
Voice: "Событие в Kafka. Schema validated по schema registry."

**Сцена 3: Spark Streaming → Iceberg (40s)**
```bash
# Терминал 3 (Spark UI)
# Показать active streaming query, "input rows": +1
```
Voice: "Spark Structured Streaming consumes batch every 30 секунд (Trigger.ProcessingTime). Записывает в Iceberg silver.fct_payments. Watermark 10 минут для late events."

**Сцена 4: dbt mart (40s)**
```bash
cd dbt && dbt run --select gold.mart_revenue_daily --vars 'date_filter: 2026-04-28'
```
Voice: "dbt aggregates silver → gold. Incremental model. 30 секунд на refresh."

**Сцена 5: Looker dashboard (20s)**
- Открыть Looker → revenue dashboard.
- Показать что число ↑ обновилось.

Voice: "Dashboard refreshed. Total revenue today $5.2M, +$42.50 от моего test event."

---

## 2:30–5:00 — Quality + observability

**Сцена 1: dbt docs (30s)**
```bash
dbt docs serve --port 8081
```
- Открыть localhost:8081 → Lineage graph.
- Click `gold.mart_revenue_daily` → upstream chain: bronze.payments → silver.fct_payments → gold.mart.

Voice: "Каждая модель имеет: source freshness 60min P1, schema tests, custom DQ tests."

**Сцена 2: Marquez lineage (30s)**
- localhost:3000 → search `gold.mart_revenue_daily`.
- Показать column-level lineage: `revenue` ← `silver.fct_payments.amount`.

Voice: "Cross-engine lineage через OpenLineage. Spark + dbt + Airflow emit. Used для GDPR investigations."

**Сцена 3: Inject failure (60s)** — DRAMATIC moment
```bash
# Терминал 4
python sandbox/inject_failure.py --table bronze.users --null-rate 0.30
```
Voice: "Сейчас сломаю — inject 30% NULL в email column."

```bash
# Подождать 60-90 секунд
# Открыть Slack → #data-alerts должен прийти message
```

**Expected Slack alert:**
```
🟡 P1 Quality Alert
Table: bronze.users
Issue: NULL rate 30% > threshold 5%
Triage: github.com/.../runbooks/null-spike.md
```

Voice: "Alertmanager routed P1 → Slack. P0 пошёл бы в PagerDuty oncall. Triage runbook ссылка inline."

**Сцена 4: Triage в Marquez (60s)**
- Открыть Marquez UI → bronze.users → последний run.
- Показать Run facets → schema NULL count.
- Voice: "Failed run. Source: Salesforce sync DAG. Owner: data-platform-team. Я бы открыл DAG в Astronomer UI и rolled back the source."

---

## 5:00–7:00 — One ADR walk: Iceberg vs Delta

**Сцена: открыть `adr/0010-storage-format.md`** (текстовый файл, читабельный screen).

Voice (2 минуты):
> "Самый non-trivial ADR — выбор Iceberg vs Delta. Context: нужен ACID + schema evolution + cross-engine read (Athena + EMR + потенциально Trino).
>
> Decision: Iceberg V2 + Glue Catalog.
>
> Why not Delta? Delta optimized для Databricks runtime. Athena поддерживает Delta read-only — нет MERGE, нет partition evolution. Это блокировало бы 3 из наших 8 use cases.
>
> Why not Hudi? Hudi operational complexity выше — нужно continuous compaction service. У меня нет SRE оffload это.
>
> Trigger to revisit: если AWS добавит native Delta MERGE в Athena ИЛИ если cost Iceberg metadata > $200/мес."

**Screen:** показать одну C4 L2 диаграмму с Iceberg-боксом highlighted.

---

## 7:00–9:00 — Cost & security highlights

**Сцена 1: Cost (30s)**
- Открыть `cost-model.md`.
- "11 components, $2365 estimated + 30% buffer = $3075 cap. NFR3 cap $4000 — 23% margin."
- Top-3 cost: Athena $850, MSK $520, S3 $380.
- "$0.0079/order — это unit economic, validated против 60% Snowflake equivalent."

**Сцена 2: Security STRIDE top-3 (45s)**
- "Top-3 critical threats:
  1. **I — Public S3 leak** → Block Public Access account+bucket level + AWS Config rule.
  2. **D — Athena cost explosion** → bytes_scanned_cutoff_per_query=1GB.
  3. **S — Marquez API spoofing** → API auth Y2 (acknowledged gap).
- Все documented в threat-model.md per-component."

**Сцена 3: GDPR demo (45s)**
```bash
# Если есть time
python scripts/delete_user.py --user-id usr-12345 --ticket GDPR-DRILL --executor demo
python scripts/verify_deletion.py --user-id usr-12345
```
Voice: "8 минут end-to-end. SLO 24h, мы под 1 часом для simple cases."

---

## 9:00–10:00 — Wrap + invitation

> "Это Retail 360 в production-ready состоянии. Что готов defend:
> - 5 ADRs с trade-off rationale.
> - $2300/мес unit economics с tagging discipline.
> - STRIDE threat model 8 компонент + GDPR runbook quarterly drilled.
> - 99.5% freshness SLO с alerting + postmortem-driven improvements.
>
> На что хотите глубже посмотреть?"

**НЕ делай:**
- Не summarize что показал ("итак, мы видели...").
- Не "thank you for watching".
- Не tease "questions?" с тишиной.

**Делай:**
- Open invitation на specific topic.
- Готов перейти в defense mode.

---

## Recording checklist

- [ ] Microphone test (recording level −12dB to −6dB).
- [ ] Screen resolution 1920×1080 (4K если recording for upload).
- [ ] Сlose все irrelevant tabs/Slack notifications.
- [ ] Disable system notifications (DND mode).
- [ ] Proper lighting for camera (если есть).
- [ ] Pre-warm все services (Marquez, dbt docs server, Looker session).
- [ ] Backup recording — alternate take если first attempt падает.
- [ ] Test playback на 1.5x speed — должно быть intelligible.

## Post-recording review

Использовать `recording-rubric.md` для self-grade. Целевой score: ≥4/5 на каждом критерии.
