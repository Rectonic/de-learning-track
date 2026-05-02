---
lesson_code: L11-02
phase: 11
order: 2
title: ADR практика — 5 ключевых решений
duration_hours: 2
prerequisites: [L11-01, L09-08]
project: P13
artifacts:
  - sandbox/templates/adr-0010-storage-format.md
  - sandbox/templates/adr-0011-query-engine.md
  - sandbox/templates/adr-0012-batch-compute.md
  - sandbox/templates/adr-0013-stream-engine.md
  - sandbox/templates/adr-0014-orchestration.md
tags: [adr, system-design, capstone, decisions]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> ADR — это **архивация мышления** в момент решения. Через год команда читает не "выбрали Iceberg, потому что я хороший", а реальные constraints, options, trade-offs времени Y. Без ADR команда повторяет дискуссии каждые 6 месяцев и не знает почему. Этот урок — практика написания 5 ADR'ов, выйденных из матрицы L11-01.

## Outcomes
- Писать ADR по полному template: Status, Context, Decision, Consequences, Alternatives, Trigger to revisit, Verification.
- Различать ADR и design doc: ADR фиксирует выбор, design doc описывает реализацию.
- Указывать конкретные **revisit triggers** (не "когда станет плохо" — измеримый порог).
- Перечислять **rejected alternatives** с честными причинами отказа (не "потому что плохо").
- Связывать ADR с requirements (F/NFR/C из L11-01) — каждое решение trace-able.

## Prerequisites
- [[L11-01-requirements-architecture-matrix]] — matrix готова, 5 решений выбраны.
- [[L09-08-mwaa-emr-serverless-adr]] — пример ADR-formatting.

## Map к каркасу
- `01_COURSE_MAP.md` → Phase 11 → "Defending architecture".
- Каждый ADR станет частью capstone repository в `docs/architecture/decisions/`.

## Концепт

> [!abstract] ADR vs Design Doc vs RFC
> **ADR** = "**мы выбрали X, потому что Y, отказались от Z, пересмотрим если W**". 1-2 страницы. Read-only после approval.
> **Design Doc** = "**вот как X реализуется**". 5-20 страниц. Iterates до implementation.
> **RFC** = "предлагаем сделать X, обсуждаем". Pre-decision discussion.
> ADR — самый компактный и самый стабильный артефакт. Главный для capstone.

### Полный template (Michael Nygard + улучшения)

```markdown
# ADR-NNNN: <Title — носит решение, не вопрос>

## Status
Proposed | Accepted | Deprecated | Superseded by ADR-NNNN

## Context
- 2-4 параграфа: что за проблема, какие constraints, какие requirements тригернули решение.
- Ссылки: requirements F/NFR/C, предыдущие ADRs.

## Decision
- 1-3 параграфа: что именно выбрали. Конкретно, без "примерно" и "возможно".

## Consequences
### Positive
- ...
### Negative (acceptable trade-offs)
- ...
### Neutral
- ...

## Alternatives considered
### <Option B>
- Brief description.
- Rejected because: <конкретная причина>.

### <Option C>
- Same.

## Trigger to revisit
- Конкретные condition, при котором надо пересматривать.
  Например: "если cost вырастет на 50% или volume 10x".

## Verification
- Как проверим что решение работает: метрика + threshold + где смотреть.
```

### Anti-patterns в ADRs

| Anti-pattern | Пример | Better |
|---|---|---|
| Вакуумное обоснование | "Iceberg — современный формат" | "Iceberg supports DELETE для F7 GDPR right-to-erasure, Parquet-only нет" |
| Скрытие рассмотренных альтернатив | "выбрали Snowflake" (без секции Alternatives) | Перечисли Redshift / Athena / Databricks с причинами отказа |
| Vague trigger | "если станет плохо" | "Если query duration p95 > 30s в течение месяца" |
| ADR-дельта без consequences | Только "что выбрали", без последствий | Обязательно перечислить trade-offs (positive AND negative) |
| Опасная формулировка | "Это лучшее решение" | "Это лучшее решение для наших constraints C1, C7 на горизонте 2 года" |

### 5 ADRs для capstone

Из матрицы L11-01:
1. **ADR-0010 Storage format** — Iceberg.
2. **ADR-0011 Query engine** — Athena.
3. **ADR-0012 Batch compute** — EMR Serverless.
4. **ADR-0013 Stream engine** — Spark Streaming.
5. **ADR-0014 Orchestration** — Astronomer Cloud + MWAA.

Каждый ADR — 1.5 часа на драфт + редактирование. Этот урок — 2 часа на 5 ADRs (агрессивно), но с template и матрицей это выполнимо.

### Verification — как мерить что решение оказалось правильным

Для каждого ADR нужна **observable метрика**:
- **ADR-0010 Iceberg**: `MERGE` performance < N seconds, GDPR delete completes < 1h.
- **ADR-0011 Athena**: query cost < $X/мес, p95 latency < 30s, scan reduction by partition projection ≥ 90%.
- **ADR-0012 EMR Serverless**: monthly cost < $Y, job duration не выросла vs старый Glue baseline.
- **ADR-0013 Spark Streaming**: end-to-end latency p99 < 5min (NFR2), DLQ rate < 0.1%.
- **ADR-0014 Astronomer**: SLA 99.9% по uptime, on-call перерыв нет ночью при штатной работе.

Если 6 месяцев метрика не достигнута → revisit.

## Шаги

1. **Read template** в `sandbox/templates/adr-0010-storage-format.md` — это образец полного ADR.
2. **Заполни 4 остальные** (0011-0014) по такому же шаблону.
3. **Cross-reference**: каждый ADR в Context упоминает requirements из L11-01.
4. **Trigger discipline**: для каждого ADR придумай конкретное numeric условие revisit.
5. **Verification metrics**: добавь observable indicator (дашборд / запрос / alert).

## Interactive scenario

> [!warning] Интервьюер: "А ты уверен что Iceberg а не Delta?"
> Стандартный наезд. У тебя ADR-0010 на руках. Что говоришь?

> [!success]- Разбор
> 1. **Recap context за 30 секунд**: "У нас GDPR right-to-erasure (F7), schema-evolution friendly (F6), team C7 знает Spark и SQL".
> 2. **Покажи что Delta рассматривал**: "Delta считается production-grade, особенно с Databricks. Я отказался по причинам: vendor-lock на Databricks для лучшей perf, экосистема Iceberg более open (поддержка Athena, Snowflake, Trino, Spark, Flink natively), Iceberg V2 spec stable since 2022".
> 3. **Trade-off acknowledge**: "Delta имеет более mature ecosystem для streaming workloads, что важно для F4. Но я обхожу это через ADR-0013 Spark Streaming + чтение Iceberg, а не Delta".
> 4. **Trigger**: "Если мы решим перейти на Databricks runtime для batch — пересмотрю в пользу Delta".
> 5. **Не оправдывайся**, не "Delta плохой". Скажи "Delta — отличный выбор для других contexts, не моего".

## AI prompts

> [!example] ADR critic
> "Вот мой ADR-0011. Будь senior architect и атакуй: 1) слабые места в Context, 2) skipped alternatives, 3) vague triggers, 4) missing consequences."

> [!example] Trigger calibration
> "Я написал trigger 'если volume сильно вырастет, пересмотреть Athena'. Помоги превратить в numeric: какой пороговое значение volume + duration + measure?"

## Quiz
[[quiz]]

## Anki
[[anki]] — deck `DE::Phase11::ADR`.

## External repos
[[external-repos]]

## Project artifact
В `retail-360-data-platform/docs/architecture/decisions/`:
- `0010-iceberg-as-table-format.md`
- `0011-athena-as-query-engine.md`
- `0012-emr-serverless-as-batch-compute.md`
- `0013-spark-streaming-as-stream-engine.md`
- `0014-astronomer-cloud-as-orchestrator.md`
- `README.md` (index по всем ADR)

## Exit criteria
- [ ] 5 ADRs заполнены полностью по template.
- [ ] Каждый ADR ссылается на ≥1 requirement из L11-01.
- [ ] Каждый ADR имеет ≥2 rejected alternatives с reasons.
- [ ] Каждый ADR имеет numeric revisit trigger.
- [ ] Каждый ADR имеет observable verification metric.
- [ ] `decisions/README.md` индексирует все ADRs со статусами.

## Spaced repetition
- **D1:** прочитай чужой ADR (см. external-repos) и идентифицируй template-секции.
- **D7:** mock defense — выбери один ADR, защищай 5 минут вслух.
- **D30:** review своих ADRs — что бы изменил после остальных Phase 11 уроков?
