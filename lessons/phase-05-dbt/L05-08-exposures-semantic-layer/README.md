---
lesson_code: L05-08
phase: 5
order: 8
title: Exposures, semantic layer basics
duration_hours: 1.5
prerequisites: [L05-02]
project: P3
artifacts: [exposures.yml, metrics.yml]
tags: [dbt, exposures, semantic-layer, metrics, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Exposures = «здесь model потребляется бизнесом» (Tableau dashboard, Notion page). Lineage до consumer. Без exposures — не понятно, что breakcomes когда `dim_customers` меняется. Plus semantic layer (metrics) делает single definition «monthly revenue» переиспользуемым.

## Outcomes
- Декларируешь exposure для BI dashboard / API endpoint.
- Видишь exposures в `dbt docs`.
- Делаешь simple `metrics.yml` для core KPIs.
- Используешь `dbt build --select +exposure:weekly_revenue` для downstream-aware run.

## Prerequisites
- [[L05-02-dbt-tests-docs-freshness|L05-02]].

## Концепт

> [!abstract] Mental model
> Exposure = downstream consumer (dashboard, ML model, API). Не materializes — только metadata. dbt docs показывает «эта model потребляется этим dashboard». Когда model breaks — знаешь кто affected.

### exposures.yml

```yaml
version: 2

exposures:
  - name: weekly_revenue_dashboard
    type: dashboard
    maturity: high
    url: https://looker.company.com/dashboards/42
    description: "Weekly revenue trends, used by exec team"
    depends_on:
      - ref('fct_orders')
      - ref('dim_customers')
    owner:
      name: Analytics Team
      email: analytics@company.com

  - name: ml_churn_features
    type: ml
    depends_on:
      - ref('dim_customers')
      - ref('fct_orders')
    owner:
      name: ML Team
      email: ml@company.com
```

### Types
- `dashboard`, `notebook`, `analysis`, `ml`, `application`.

### Metrics (semantic layer)

dbt MetricFlow / Semantic Layer (formerly `metrics.yml`):

```yaml
version: 2

semantic_models:
  - name: orders
    model: ref('fct_orders')
    entities:
      - name: order_id
        type: primary
      - name: customer_id
        type: foreign
    dimensions:
      - name: order_date
        type: time
        type_params:
          time_granularity: day
    measures:
      - name: revenue
        agg: sum
        expr: paid_amount_usd

metrics:
  - name: weekly_revenue
    type: simple
    description: "Total weekly paid revenue USD"
    type_params:
      measure: revenue
```

### Workflow

```bash
dbt build --select +exposure:weekly_revenue_dashboard
# Builds all upstream models and tests
```

## Шаги
1. Создай 2 exposures (dashboard, ml).
2. `dbt docs generate && dbt docs serve` → see exposure node в DAG.
3. Заведи 1 metric.
4. `dbt build --select +exposure:my_dashboard`.

> [!warning] Сценарий
> Stakeholder спрашивает «если я уберу `dim_customers.customer_tier`, что сломается?»

> [!success]- Разбор
> `dbt ls --select +column:customer_tier --resource-type exposure`. Покажет dashboards/ML/API affected. Без exposures — gut feeling.

## Quiz
[[L05-08-exposures-semantic-layer/quiz|Quiz]]

## Anki
[[L05-08-exposures-semantic-layer/anki.csv|anki.csv]]

## External repos
[[L05-08-exposures-semantic-layer/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `models/exposures.yml`, `models/semantic/metrics.yml`.

## Exit criteria
- [ ] 2+ exposures (dashboard + ML).
- [ ] Owner + URL + description заполнены.
- [ ] `dbt docs` показывает exposures в lineage.
- [ ] 1 metric definition.

## Spaced repetition
- D7: 5 типов exposure.
- D30: метрика vs measure разница.
