---
lesson_code: L05-07
phase: 5
order: 7
title: Seeds и static reference data
duration_hours: 1
prerequisites: [L05-01]
project: P3
artifacts: [seeds/country_codes.csv]
tags: [dbt, seeds, reference-data, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Country codes, currency rates, status mappings — small reference tables (<1000 rows) которые change rarely. Хранить в bronze ingestion overkill. Seeds = CSV в repo → table.

## Outcomes
- Создаёшь `seeds/country_codes.csv`.
- Конфигуришь `column_types` в dbt_project.yml.
- `dbt seed` — загружаешь.
- Используешь как `{{ ref('country_codes') }}` в моделях.

## Prerequisites
- [[L05-01-dbt-init-sources-staging|L05-01]].

## Концепт

> [!abstract] Mental model
> Seed = CSV file под `seeds/` → dbt создаёт table при `dbt seed`. Версионируется в git. Идеально для small static lookup. НЕ для больших data (>10K rows — есть API/file ingest).

### CSV layout

```csv
country_code,country_name,region,currency
US,United States,Americas,USD
CA,Canada,Americas,CAD
GB,United Kingdom,EMEA,GBP
DE,Germany,EMEA,EUR
JP,Japan,APAC,JPY
```

### Config в dbt_project.yml

```yaml
seeds:
  retail360:
    +schema: reference
    country_codes:
      +column_types:
        country_code: varchar(2)
        country_name: varchar(64)
        region: varchar(8)
        currency: varchar(3)
```

### Использование в model

```sql
select
    o.order_id,
    o.amount_usd,
    cc.region,
    cc.currency
from {{ ref('stg_orders') }} o
left join {{ ref('country_codes') }} cc on cc.country_code = o.country_code
```

### Schema.yml для seeds

Тоже можно tests + descriptions:

```yaml
seeds:
  - name: country_codes
    description: "ISO-3166 alpha-2 country codes"
    columns:
      - name: country_code
        tests: [not_null, unique]
```

### Workflow

```bash
dbt seed                    # load all
dbt seed --select country_codes  # one
dbt seed --full-refresh     # truncate + reload
```

### Когда НЕ seed

❌ Sales data (changes daily) → bronze ingestion.
❌ User tables (>10K rows) → API.
❌ PII или secrets → ingestion с masking.

## Шаги
1. Создай `seeds/country_codes.csv` (10 rows).
2. Config `column_types`.
3. `dbt seed`.
4. JOIN в `fct_orders`.

> [!warning] Сценарий
> Seed `pricing_tiers.csv` обновляется маркетингом раз в неделю. Что делаешь?

> [!success]- Разбор
> 1. PR-driven workflow: marketing edits CSV в branch → review → merge.
> 2. Schedule `dbt seed --select pricing_tiers` каждые 24h.
> 3. dbt test что rates non-negative.

## Quiz
[[L05-07-seeds-and-reference-data/quiz|Quiz]]

## Anki
[[L05-07-seeds-and-reference-data/anki.csv|anki.csv]]

## External repos
[[L05-07-seeds-and-reference-data/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `seeds/country_codes.csv`, `seeds/_seeds.yml`.

## Exit criteria
- [ ] Seed loaded в reference schema.
- [ ] column_types explicit.
- [ ] Tests на seed columns.
- [ ] Used в downstream model via ref().

## Spaced repetition
- D7: когда seed, когда не seed.
- D30: dbt seed --full-refresh когда.
