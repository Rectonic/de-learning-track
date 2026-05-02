# Retail 360 — Data Quality Policy

## Versioning
- Owner: boris
- Review cadence: quarterly
- Last review: 2026-04-28

## Tiers

### Tier 1 — Gold layer (executive dashboards, $-impact)
**Examples:** `fct_orders`, `dim_customers_scd`, `mart_revenue_daily`.

| Dimension | Test | SLO |
|---|---|---|
| Completeness | row_count > 0, NOT NULL по PK + measure cols | 100% |
| Validity | amount > 0, country IN (allowed list) | 100% |
| Accuracy | reconcile с source-of-truth (Postgres OLTP) еженедельно | drift < 0.1% |
| Consistency | sum(orders.amount) == sum(payments.amount) ± 0.01% | 99% |
| Timeliness | freshness < 4 hours | 99% дней |
| Uniqueness | unique по `(order_date, order_id)` | 100% |

**Severity ladder:** любой test fail в Tier 1 = **P1** (P0 если exec видит пустой dashboard).

### Tier 2 — Silver layer (analytics)
**Examples:** `stg_orders`, `int_orders_enriched`.

- Schema tests + freshness < 12h.
- **Severity ladder:** test fail = **P2**.

### Tier 3 — Raw / staging
**Examples:** `raw.orders_events`, ingest landing.

- Best-effort. Failures logged, не paged.
- **Severity ladder:** **P3**.

## Severity matrix

| Severity | Trigger | Реакция | Owner |
|---|---|---|---|
| P0 | Exec dashboard сломан, $impact видим | Page on-call, status update в exec channel в течение 15 min | boris |
| P1 | Tier 1 test fail, downstream blocked | Same-day fix, status update в team channel | boris |
| P2 | Tier 2 test fail, workaround есть | Current sprint | boris |
| P3 | Tier 3 / cosmetics | Backlog | boris |

## Escalation path

1. Alert → Slack `#retail360-data-alerts`.
2. P0/P1 → SMS / phone (не реализовано пока — workaround: PagerDuty Free tier).
3. >2h без response — escalate manager.

## Communication template
> "Hi team, [dataset] показывает [issue]. Severity [P0–P3]. ETA fix: [time]. Workaround: [...]"

## Verification
- dbt model `meta` блок содержит `severity: P1/P2/P3`.
- Owner для каждой Tier 1 модели проставлен в `schema.yml` как `meta.owner`.
- Quality dashboard (см. L10-05) показывает SLI/SLO compliance.
