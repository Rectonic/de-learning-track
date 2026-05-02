---
lesson_code: L10-05
phase: 10
order: 5
title: Freshness, volume, alerts
duration_hours: 1.5
prerequisites: [L10-01, L05-02, L06-01]
project: P11
artifacts:
  - sandbox/templates/health.sql
  - sandbox/templates/freshness_check.py
  - sandbox/templates/volume_anomaly.sql
  - sandbox/templates/alert_routing.yml
tags: [freshness, volume, anomaly, alerts, observability, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Тесты dbt и GE ловят **value violations** (NULL там где нельзя, FK не сходятся). Они **не ловят молчаливые поломки**: pipeline отработал успешно, но выкатил 0 строк или 50% от вчера. Freshness и volume — это два самых дешёвых сигнала, которые ловят 80% инцидентов до того, как их найдёт бизнес. Урок про то, как считать оба, как ставить пороги и как роутить алерты, не утопая в шуме.

## Outcomes
- Считать freshness таблицы тремя способами: dbt source freshness, custom SQL, `MAX(updated_at)` против ожидаемой задержки.
- Считать volume baseline: rolling avg по 14 дням + 3-sigma threshold + сравнение с днём недели.
- Различать **freshness SLO** vs **freshness SLA** — что мерим vs что обещаем бизнесу.
- Роутить алерты по тяжести: P0/P1 → PagerDuty, P2/P3 → Slack channel, без дублей.
- Избегать alert fatigue через grouping, suppression, и обязательный postmortem на FP-алерт.

## Prerequisites
- [[L10-01-quality-dimensions-severity]] — severity levels P0–P3 и SLO определены.
- [[L05-02-dbt-tests-docs-freshness]] — dbt source freshness уже работает.
- [[L06-01-airflow-astro-first-dag]] — есть DAG для добавления sensor/alert task.

## Map к каркасу
- `01_COURSE_MAP.md` → Phase 10 → "Detection layer".
- `02_PROJECT_CATALOG.md` → P11 (Observability platform) → freshness/volume dashboards.
- `03_REINFORCEMENT_SYSTEM.md` → application cards (decide threshold values).

## Концепт

> [!abstract] Freshness vs Volume — два независимых сигнала
> **Freshness** = насколько свежие данные. Метрика: `now() - max(event_time)` или `now() - last_pipeline_run`. Падение freshness = pipeline не запустился / завис / задержался.
> **Volume** = сколько данных пришло. Метрика: rowcount per partition / per hour / per day. Падение volume при нормальной freshness = pipeline отработал, но source отдал меньше (upstream API down, Kafka producer задеплоил баг, schema change дропнула строки в фильтре).

### Три способа мерить freshness

**1. dbt source freshness** (см. [[L05-02-dbt-tests-docs-freshness]]):
```yaml
sources:
  - name: raw
    tables:
      - name: orders
        loaded_at_field: ingested_at
        freshness:
          warn_after: {count: 6, period: hour}
          error_after: {count: 12, period: hour}
```
Запускается через `dbt source freshness`. Кладёт результат в `target/sources.json`. Минус: только для source-таблиц, требует `loaded_at_field`.

**2. Custom SQL freshness**:
```sql
SELECT
  table_name,
  MAX(updated_at) AS last_update,
  EXTRACT(EPOCH FROM (now() - MAX(updated_at))) / 60 AS minutes_stale
FROM warehouse.fct_orders;
```
Универсально для любой колонки. Можно ставить thresholds в Airflow sensor task.

**3. Pipeline-level freshness** (через OpenLineage / Airflow):
```sql
SELECT job_name, MAX(end_time) AS last_run
FROM lineage.runs
GROUP BY job_name;
```
Меряет "когда последний раз pipeline отработал успешно", даже если в таблице нет `updated_at`.

### Volume baseline

Naive подход: "rowcount < 1000 → alert". Ломается в выходные / на holidays. Лучше:

**Rolling 14-day baseline + 3-sigma**:
```sql
WITH daily AS (
  SELECT DATE(event_time) AS d, COUNT(*) AS rows
  FROM fct_orders
  WHERE event_time >= now() - INTERVAL '15 days'
  GROUP BY 1
),
stats AS (
  SELECT AVG(rows) AS mu, STDDEV(rows) AS sigma
  FROM daily
  WHERE d < CURRENT_DATE
)
SELECT
  d, rows, mu, sigma,
  CASE
    WHEN rows < mu - 3 * sigma THEN 'LOW_ANOMALY'
    WHEN rows > mu + 3 * sigma THEN 'HIGH_ANOMALY'
  END AS status
FROM daily, stats
WHERE d = CURRENT_DATE;
```

**Day-of-week aware**: часто weekend trafic = 30% от weekday. Считай baseline по `DAYOFWEEK(d)`-группе.

### Alert routing

Без routing — два шторма за неделю и команда mute-ает канал. С routing — каждый алерт идёт **только к тому, кто может починить**.

| Severity | Канал | Ответ |
|---|---|---|
| P0 (revenue down) | PagerDuty (oncall) | <15 мин ack, рабочий час night |
| P1 (key SLO breach) | PagerDuty business-hours | <1 час ack |
| P2 (degraded, не критично) | Slack `#data-alerts` | <1 рабочий день |
| P3 (warning, тренд) | Email digest 1×день | разбор на еженедельном sync |

### SLO vs SLA

- **SLO** = внутренняя цель. Например, "freshness `fct_orders` < 1ч в 99.5% времени по месяцу".
- **SLA** = внешнее обещание (контракт). У DE редко бывает к бизнесу formally, но к downstream командам — да.
- **Error budget** = `1 - SLO`. Если SLO = 99.5%, error budget = 3.6 часа downtime/мес. Когда budget сожжён — freeze фич, фокус на reliability.

### Alert fatigue antidotes

1. **Grouping**: 50 моделей упали из-за одного broken upstream → один alert ("upstream X down, 50 downstream affected"), не 50.
2. **Suppression**: если P0 уже горит — глушим P2/P3 от того же job на 1 час.
3. **Hysteresis**: trigger при пересечении threshold + минимум 2 последовательных measurements (не флапит).
4. **FP-postmortem**: каждый ложный алерт = тикет "почему сработало?". Threshold подкручивается, а не игнорируется.

## Шаги

1. **Freshness SQL** в `sandbox/templates/health.sql` — меряет 5 ключевых таблиц + кладёт в `data_quality.freshness_history`.
2. **Volume baseline** в `volume_anomaly.sql` — считает rolling 14d mean/stddev и flag.
3. **Airflow sensor**: задача в DAG, вызывающая `freshness_check.py` после ingest. На FAIL — push в Slack via webhook.
4. **Routing**: `alert_routing.yml` — yml-конфиг на стороне Alertmanager / DAG callback. Маппинг severity → канал.
5. **Dashboard**: Grafana / Metabase панель — freshness heatmap (зелёный/жёлтый/красный) + volume trend lines с baseline.

## Interactive scenario

> [!warning] "Pipeline зелёный, дашборд пустой"
> 09:30 утра. Все Airflow DAG'и зелёные. dbt run прошёл. GE checkpoint success=True. Но `mart_revenue` за сегодня показывает 0 заказов. Бизнес уже спрашивает.

> [!success]- Разбор
> Это classical **silent failure**. Все тесты прошли потому что пустой результат не нарушает constraints (NULL ≠ нарушение, если колонка nullable; rowcount 0 не падает на range-теста "amount > 0").
>
> **Что упустили в проекте:**
> 1. **Volume threshold** на `fct_orders`: ожидаемо 5000±500 строк/день, фактически 0. Должен был сработать alert.
> 2. **Freshness относительно ingest time**: `MAX(event_time)` показывает вчерашний день — alert "stale data".
> 3. **Source freshness в dbt**: если `loaded_at_field=ingested_at`, и ingest упал, dbt поймал бы.
>
> **Что чинить сейчас:**
> 1. Добавить `dbt_expectations.expect_table_row_count_to_be_between(min_value=4000)` на `fct_orders`.
> 2. Добавить `health.sql` job, который пишет в `data_quality.freshness_history` и алертит на `>4h stale`.
> 3. Postmortem с RCA: почему ingest API вернул 0 строк? Скорее всего — auth-токен expired, провайдер вернул 401 → naive код принял как empty array.
> 4. Action items: error handling в ingestion (raise on HTTP 4xx), volume guard в dbt, alert на pipeline duration <30s (нормальный run = 5 мин, "успешный" run в 10 секунд = подозрительно).

## AI prompts

> [!example] Threshold tuning
> "У меня rowcount `fct_orders` за 14 дней: [список значений]. Подсчитай mu, sigma, 3-sigma bounds. Какие из последних 3 дней вне bounds? Какой threshold я бы поставил с DoW-разбивкой?"

> [!example] Alert deduplication
> "Я получил 47 Slack-алертов за вечер: 30 из них упоминают `dbt run failed for X`. Помоги придумать grouping rule, чтобы это слилось в один alert с counter."

## Quiz
[[quiz]]

## Anki
[[anki]] — deck `DE::Phase10::Alerting`.

## External repos
[[external-repos]]

## Project artifact
В `retail-360-data-platform`:
- `dbt/models/data_quality/health.sql` — материализуется в Postgres.
- `airflow/dags/freshness_monitor.py` — каждые 30 мин check + Slack webhook.
- `docs/alert-runbook.md` — what to do when X fires.
- `docs/slo-dashboard.md` — список SLO с error budget tracking.

## Exit criteria
- [ ] `health.sql` пишет freshness в таблицу истории.
- [ ] `volume_anomaly.sql` считает 3-sigma bounds.
- [ ] DAG `freshness_monitor` запускается каждые 30 мин и шлёт Slack alert.
- [ ] `alert_routing.yml` мапит severity → канал.
- [ ] Документирован SLO для 5 mart-таблиц с error budget.

## Spaced repetition
- **D1:** залей синтетику `event_time = '2026-04-25'` (3 дня назад) → запусти health.sql → должен подсветить stale.
- **D7:** имитируй volume drop (DELETE 90% строк) → volume_anomaly.sql ловит LOW_ANOMALY.
- **D30:** проведи postmortem на самый старый FP-alert и поправь threshold.
