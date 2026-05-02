# Postmortem: NULL spike в dim_customers.email — INC-2026-04-28

**Severity:** P1
**Date:** 2026-04-28
**Authors:** Bois Khon Kattakhodjaev (DE on-call), [reviewer]
**Status:** Draft → review → approved

---

## 1. Summary

В период 02:30–04:15 UTC, 28 апреля 2026, mart `mart_revenue_daily` не обновлялся из-за каскадной ошибки в upstream `dim_customers`: ~25% строк за день получили `email = NULL` в результате schema-drift в Salesforce-источнике. dbt run падал на downstream трансформации, ожидающей non-null email. Mitigation через workaround `coalesce(email, 'unknown')` развёрнут в 04:15 UTC. RCA — отсутствие data contract review между DE и Salesforce-командой; bronze слой не имел `not_null` теста на email.

## 2. Impact

- **Time blind:** 02:30 (incident start) — 03:14 (first alert) = **44 min undetected**.
- **Time degraded:** 03:14 — 04:15 = **61 min mart unavailable**.
- **Affected datasets:** `mart_revenue_daily`, `mart_customer_engagement`, `dashboard_revenue` (downstream).
- **Affected users:** 12 BI consumers (revenue dashboard, exec morning brief).
- **Revenue impact:** none (это analytical, не transactional path).
- **Severity:** P1 (analytical pipeline, key SLO breach, not customer-facing).

## 3. Timeline (UTC)

| Time | Event | Actor |
|---|---|---|
| 02:30 | Salesforce CDC stream начинает отдавать events с `email=null` | external |
| 03:00 | dbt scheduled run starts | airflow |
| 03:00 | `dbt run --select +dim_customers` succeeds (нет not_null теста на bronze) | dbt |
| 03:05 | `dbt run --select +mart_revenue_daily` FAILS на downstream test | dbt |
| 03:14 | freshness_check.py детектит `mart_revenue_daily` stale > 30min, шлёт PagerDuty P1 | airflow |
| 03:16 | On-call ack PagerDuty, открывает Marquez | Bois |
| 03:18 | Identify upstream `dim_customers` last run successful, но email NULL=25% | Bois |
| 03:30 | Slack #data-incidents: "P1 mart_revenue_daily failed, 25% null email upstream, investigating" | Bois |
| 03:45 | Quick PR с `coalesce(email, 'unknown@unknown.com')` в downstream model, merge with [INCIDENT] tag | Bois |
| 04:00 | dbt rerun mart_revenue_daily, succeeds | airflow |
| 04:15 | Mitigation confirmed: dashboards refreshed, BI users unblocked | Bois |
| 04:20 | Salesforce-команда пингована в #integrations о schema change | Bois |

- **MTTD:** 44 min
- **MTTM:** 61 min after detection (105 min total degraded)
- **MTTR:** open (action items below)

## 4. Root Cause Analysis

### 5 Whys

1. **Почему mart_revenue_daily упал?** Downstream test `not_null email` упал.
2. **Почему был NULL email?** Source CDC отдал event с `email=null`.
3. **Почему source отдал null?** Schema в Salesforce поменяли — поле стало `optional`.
4. **Почему мы не заметили на bronze слое?** dbt тест `not_null` стоит только на staging (`stg_customers`), не на bronze. Bronze считался "trust source".
5. **Почему trust source без проверки?** Не было ритуала ревью schema contracts с upstream-командой Salesforce.

### Системная причина
**Отсутствие data contract review process.** Команды деплоят schema-changes независимо, без коммуникации с downstream consumers.

## 5. What went well

- Freshness alert (`L10-05`) сработал в 30 минут после первого failed run — без него incident мог продлиться до 09:00 (morning brief).
- Marquez lineage позволил за 4 минуты найти upstream column-level cause.
- Workaround merge без длинного review — incident mode work as designed.

## 6. What went poorly

- **Bronze layer без тестов**: не было `not_null email` на bronze.fct_customers, поэтому 30 минут "тихо" пропускали кривые данные дальше.
- **Volume threshold отсутствовал**: 25% null не был anomaly-flagged. Если бы был — детект за 5 минут вместо 44.
- **Нет data contract** с Salesforce-командой → schema change прошла без warning.
- **Detection через downstream failure** — позднее, чем нужно.

## 7. Lessons Learned

1. **"Trust source" — ловушка**: без формального contract это просто "пока не сломалось".
2. **Тесты на bronze дешевле тестов на staging**: ловят раньше + понятнее RCA.
3. **Volume anomaly detection — must-have, не nice-to-have**.

## 8. Action Items

| AI | Type | Owner | Deadline | Ticket |
|---|---|---|---|---|
| Add `not_null email` test on bronze.customers | quick-win | Bois | 2026-05-02 | DE-241 |
| Add `expect_column_proportion_of_unique_values_to_be_between` for email | quick-win | Bois | 2026-05-02 | DE-242 |
| Establish quarterly schema contract review with Salesforce DE | systemic | Lead DE | 2026-06-15 | DE-243 |
| Document Salesforce → bronze data contract as ADR-0015 | systemic | Bois | 2026-05-09 | DE-244 |
| Add volume anomaly job to existing freshness_check (3-sigma) | quick-win | Bois | 2026-05-05 | DE-245 |
| Write runbook for "null spike in dim_customers" | quick-win | Bois | 2026-05-02 | DE-246 |

## 9. Supporting evidence

- Marquez lineage screenshot: `evidence/2026-04-28-marquez-graph.png`
- dbt run logs: `evidence/2026-04-28-dbt-run.log`
- Freshness check output: `evidence/2026-04-28-freshness-history.csv`
- PR с workaround: `evidence/PR-INC-2026-04-28.diff`
