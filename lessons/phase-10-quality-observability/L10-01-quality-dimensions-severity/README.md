---
lesson_code: L10-01
phase: 10
order: 1
title: Quality dimensions и severity P0–P3
duration_hours: 1.5
prerequisites: [L05-02]
project: P5
artifacts: [quality-policy.md, severity-matrix.md]
tags: [quality, governance, severity, sli, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> «Данные сломаны» — слишком общо. Команда не может реагировать. Нужны **6 dimensions** (completeness, validity, accuracy, consistency, timeliness, uniqueness) и **severity P0–P3** для приоритизации. Этот урок задаёт vocabulary и policy для всех остальных DQ-уроков.

## Outcomes

После урока ты можешь:
1. Описать 6 quality dimensions с определением и тестом.
2. Классифицировать инцидент в severity P0/P1/P2/P3.
3. Написать `quality-policy.md` для retail360 проекта.
4. Связать quality issues с SLA / SLO / SLI на data product.

## Prerequisites

- [[L05-02-dbt-tests-docs-freshness|L05-02]] — dbt tests, freshness.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 10.
- `02_PROJECT_CATALOG.md` → P5 quality.
- `03_REINFORCEMENT_SYSTEM.md` → failure-mode карточки.

## Концепт

> [!abstract] Mental model
> Data quality — не abstract «данные хорошие». Это **измеримые dimensions**, каждое — конкретный test. Severity — не «насколько плохо», а «насколько срочно реагируем». P0 = stop-the-world, $impact, exec exposure. P3 = bug в backlog.

### 6 quality dimensions

| Dimension | Определение | Пример теста |
|---|---|---|
| **Completeness** | Всё ли там, что должно быть? | row count vs source, NOT NULL columns |
| **Validity** | Соответствуют ли значения формату/типу/range? | `amount > 0`, regex для email |
| **Accuracy** | Соответствуют ли значения реальности? | reconcile с source-of-truth |
| **Consistency** | Согласованы ли значения между системами? | order_total == sum(order_items.price) |
| **Timeliness** | Свежие ли данные? | `max(updated_at)` < N часов |
| **Uniqueness** | Нет ли дублей по PK? | `COUNT(*) == COUNT(DISTINCT id)` |

Запомни: **C-V-A-C-T-U** (completeness, validity, accuracy, consistency, timeliness, uniqueness).

### Severity matrix

| Severity | Critical when | Examples | Реакция |
|---|---|---|---|
| **P0** | Production data product сломан, exec видит пустые dashboards | `fct_orders` пустой; revenue dashboard 0 на сегодня | Page on-call, all hands |
| **P1** | Критичный downstream сломан, business decision blocked | dbt run падает; источник freshness > 24h | Same-day fix |
| **P2** | Известный bug, workaround есть, NOT business-blocking | один country пропадает в фильтре, кросс-валюта чуть-чуть off | Current sprint |
| **P3** | Косметика, debt, hardening | warning тест не падает но «может» | Backlog, batch fixes |

### SLA / SLO / SLI для data product

- **SLI** (indicator) = numerical measure: «freshness lag в минутах».
- **SLO** (objective) = target внутри: «freshness < 60 min для 99% запусков».
- **SLA** (agreement) = consumer-facing: «99% дни данных есть к 9am». Нарушение — money/credit.

Без SLI нет SLO. Без SLO нет alerting. Это причина, почему «alert на всё» не работает: нет ground truth «что норма».

### Quality policy template

`docs/quality-policy.md`:

```markdown
# Retail360 Data Quality Policy

## Tier 1 (gold layer, exec dashboards)
- All columns NOT NULL: validate by dbt schema tests.
- Freshness: max(loaded_at) < 4 hours, 99% of days.
- Uniqueness: PK по `(order_date, order_id)`.
- Severity ladder: any tier 1 test failure = P1.

## Tier 2 (silver, analytics)
- Schema tests, freshness < 12h.
- Severity ladder: failure = P2.

## Tier 3 (raw / staging)
- Best-effort, no SLO. Failures logged, not paged.
```

### Anti-patterns

- **«Все тесты P1»** — alert fatigue, ignored.
- **Нет owner** — никто не реагирует.
- **Нет escalation path** — P0 ушёл в Slack channel «#data» в 11pm пятница, никого нет.
- **Тесты без severity** — дбт fail падает одинаково для P0 и P3.
- **«Quality = тесты в dbt»** — забыли source freshness, schema drift, accuracy.

## Шаги

1. Сделай таблицу 6 dimensions для retail360 — какой dimension покрыт каким тестом.
2. Расклассифицируй 5 потенциальных incidents в P0–P3.
3. Напиши `quality-policy.md` для своего проекта.
4. Свяжи каждый tier с SLO.

## Interactive scenario

> [!warning] Ситуация
> 8:55 утра. Dashboard «Daily revenue» показывает $0 за вчера. Exec встреча в 9:00. Что делаешь?

> [!success]- Разбор
> 1. **P0** — exec dashboard сломан. Page on-call (если есть).
> 2. **Quick triage:** completeness (row count в `fct_orders` vs source) или timeliness (вчерашний `loaded_at` < 1 day)?
> 3. Если completeness = 0 → проблема в pipeline (вероятно freshness — dbt не запустился). Если loaded_at вчерашний, но revenue=0 → bug в transformation (validity/accuracy).
> 4. **Communication:** в 8:58 ping в exec channel: «Aware of issue, ETA 30 min». Это снимает 50% pressure.
> 5. Postmortem (см. L10-06) — почему не сработал alert на freshness?

## AI prompts

> [!example] Severity classifier
> "У меня инцидент: `fct_orders` сегодня имеет 80% от ожидаемого row count. Какой severity (P0-P3)? Какие уточняющие вопросы стоит задать (freshness, retention, source health)?"

> [!example] Policy generator
> "Сгенерируй data quality policy для retail360 medallion (raw/silver/gold). Включи 6 dimensions, severity matrix, owner для каждого tier, escalation path."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
docs/quality/quality-policy.md
docs/quality/severity-matrix.md
```

## Exit criteria

- [ ] Знаешь 6 dimensions (мнемоника CVACTU).
- [ ] Можешь классифицировать инцидент в P0/P1/P2/P3.
- [ ] Quality policy для retail360 написан.
- [ ] Понимаешь SLA vs SLO vs SLI.

## Spaced repetition

- D1: повторить 6 dimensions с примерами тестов.
- D7: расклассифицировать 5 свежих github issues в severity.
- D30: review quality policy на актуальность.
