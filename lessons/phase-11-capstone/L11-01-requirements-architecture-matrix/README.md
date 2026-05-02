---
lesson_code: L11-01
phase: 11
order: 1
title: Requirements → architecture matrix
duration_hours: 2
prerequisites: [L01-05, L05-08, L09-08, L10-01]
project: P13
artifacts:
  - sandbox/templates/requirements.md
  - sandbox/templates/architecture-matrix.md
  - sandbox/templates/c4-context.excalidraw.md
tags: [capstone, system-design, requirements, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Capstone-ревью / system design interview оценивают не код, а способность **переходить от бизнес-требований к архитектурным решениям**. Хорошая матрица "requirement → constraint → component → trade-off" показывает: ты не выбрал dbt потому что модно, а потому что у тебя batch-only + аналитики хотят SQL + warehouse уже есть. Этот урок — каркас, который ты будешь заполнять в L11-02..L11-04.

## Outcomes
- Превратить расплывчатый запрос ("нужна data-платформа для Retail 360") в structured requirements: functional, non-functional (SLA, scale, latency), constraints (budget, team).
- Построить decision matrix: requirement → component options → выбранное → trade-offs.
- Нарисовать C4 context-диаграмму (внешние системы, основные потоки).
- Идентифицировать 5 ключевых решений, которые потом разворачиваются в ADRs (L11-02).
- Защищать выбор без "потому что хайп" — каждый component обоснован конкретным requirement.

## Prerequisites
- [[L01-05-kimball-grain-facts-dims]] — понимаешь grain и dimensional model.
- [[L05-08-exposures-semantic-layer]] — что такое contract с downstream.
- [[L09-08-mwaa-emr-serverless-adr]] — пример trade-off анализа.
- [[L10-01-quality-dimensions-severity]] — SLO/SLA terminology.

## Map к каркасу
- `01_COURSE_MAP.md` → Phase 11 → "System design and capstone defense".
- `02_PROJECT_CATALOG.md` → P13 (Capstone).
- Все ADR из L11-02 будут ссылаться на эту матрицу.

## Концепт

> [!abstract] Requirements ≠ functionality. Requirements + constraints → architecture.
> "Платформа для Retail 360" — не requirement. Это **запрос**. Превращается в requirements когда ты вытащил: какие источники, какие SLAs, кто consumer, какой бюджет, какая команда. Только после этого можно осмысленно выбирать между Snowflake и Redshift.

### Структура requirements

**Functional (что делать):**
- F1. Daily ingest 5 источников: Postgres OLTP, Salesforce CRM, Stripe events, S3 files (CSV from partners), Kafka clickstream.
- F2. End-to-end lineage от source до dashboard.
- F3. Self-service SQL для analysts.
- F4. Real-time для fraud detection (стрим параллелен batch).
- F5. Backfill последние 90 дней без manual touch.

**Non-functional (как именно):**
- NFR1. Freshness SLO: batch marts < 6h за 99.5%, fraud detection < 5min за 99.9%.
- NFR2. Volume: 10M orders/день pic, ~3TB/мес.
- NFR3. Cost ceiling: $4000/мес total cloud + tools.
- NFR4. Recovery: full backfill < 24h.
- NFR5. Compliance: GDPR (PII identification, right to erasure ≤ 30 дней).

**Constraints (что не сдвинуть):**
- C1. Команда 3 DE, нет dedicated DataOps.
- C2. AWS-only (existing org-wide commitment).
- C3. Главный analytics tool — Tableau (legacy).
- C4. CI/CD на GitHub.
- C5. Postgres OLTP не отдадим под heavy reads.

### Architecture matrix (ядро урока)

| Requirement | Component options | Choice | Trade-off accepted |
|---|---|---|---|
| F1 batch ingest | Custom Python / Airbyte / Fivetran | Custom Python + Airbyte для лёгких | $0 vs Fivetran $1500/мес; +operational burden |
| F1 stream ingest | Kafka (MSK) / Kinesis | MSK Serverless | Kinesis дешевле малых, но MSK = open-source compatibility |
| F1 storage raw | S3 / Postgres / Snowflake | S3 + partitioned parquet | Cheapest, но требует своего query layer |
| F2 lineage | OpenLineage+Marquez / DataHub | OL emit + Marquez first, DataHub later | DataHub хочет 6 мес setup; не сейчас |
| F3 self-service SQL | Athena / Trino / Redshift / Snowflake | Athena + dbt | Pay-per-query, no cluster ops; dbt уже знает команда |
| F4 fraud realtime | Spark Streaming / Flink / Lambda | Spark Streaming на EMR Serverless | Flink быстрее, но команда знает Spark из batch |
| F5 backfill 90d | Manual scripts / Airflow params / dbt --vars | Airflow params + idempotent dbt | Один интерфейс, нет отдельного backfill-скрипта |
| NFR1 freshness | mart pull every 4h / стрим / CDC | dbt каждые 2ч + CDC для critical | Cost vs simplicity |
| NFR3 cost | Snowflake / Redshift / Athena+dbt | Athena+dbt | Snowflake $$$, Redshift always-on; Athena ~ $400/мес |
| NFR5 GDPR | Tag-based deletion / hash-pseudonym / row-level | Iceberg + delete-by-key | Iceberg supports DELETE; Parquet-only нет |
| C1 small team | Tools requiring devops vs managed | Astronomer Cloud / EMR Serverless / Athena | Managed everything we can |

### C4 model basics

**Level 1 — System Context**: что внутри (Retail 360 Platform), что снаружи (источники, downstream consumers, людей).
**Level 2 — Containers**: каркас платформы (S3 lake, Athena, dbt, Airflow, Marquez, Tableau).
**Level 3 — Components**: внутри dbt (sources, staging, marts).
**Level 4 — Code**: для capstone обычно skip.

Достаточно Level 1+2 для defense за 30 минут. Level 3+ оставляй на follow-up.

### Five key decisions для ADRs

Из 30-50 решений в матрице выделяй 5 самых нагружённых:
1. **Storage format** (Iceberg vs Delta vs Parquet) — влияет на все downstream.
2. **Compute** (Athena vs Snowflake vs DataBricks) — определяет cost shape.
3. **Orchestration** (Airflow MWAA vs Astronomer vs Dagster).
4. **Streaming engine** (Flink vs Spark Streaming vs Kafka Streams).
5. **Lineage backend** (Marquez vs DataHub vs OpenMetadata).

Они становятся ADR-0010..0014 в L11-02.

## Шаги
1. **Requirements doc** в `sandbox/templates/requirements.md`. Все требования пронумерованы (F1, NFR1, C1).
2. **Architecture matrix** — заполнить таблицу для своего capstone (всех 30+ решений).
3. **C4 Level 1**: Excalidraw диаграмма с 5 внешними системами и 1 центральным боксом "Retail 360".
4. **C4 Level 2**: containers внутри. 8-12 boxes max.
5. **Identify 5 для ADR**: пометить их в матрице, в `decisions-to-document.md` написать что обосновываем.

## Interactive scenario

> [!warning] Интервьюер: "Зачем тебе data lake? Кладите всё в Snowflake."
> Ты на 30-минутной system design сессии. Интервьюер давит на одну из твоих архитектурных развилок. У тебя есть матрица — что делаешь?

> [!success]- Разбор
> 1. **Не оправдывайся**. "Snowflake — отличный вариант, у меня в матрице был такой выбор". Покажи что **рассмотрел** альтернативу.
> 2. **Покажи requirement+constraint**: "У меня NFR3 cost ceiling $4000/мес и Volume 3TB новых данных. Snowflake credits на этом объёме обходятся ~$2500/мес только storage+compute, плюс dev environment. Athena pay-per-query на тех же 3TB — ~$300-500."
> 3. **Покажи trade-off**: "Я принял на себя cost дополнительной operational complexity (S3 lifecycle, partition projection, manual schema evolution). Это окупается на 3-летнем горизонте при моих 3 DE."
> 4. **Покажи trigger to revisit**: "Если volume вырастет 10x или появится heavy ad-hoc analytics traffic от не-SQL пользователей — пересмотрю в пользу Snowflake".
>
> Это и есть **архитектурное мышление**: не "я выбрал X", а "я выбрал X для этих constraints, акцептил эти trade-offs, и знаю при каких условиях пересмотрю".

## AI prompts

> [!example] Requirements extraction
> "Я скажу тебе одно предложение бизнес-запроса. Помоги вытащить F (functional), NFR (non-functional), C (constraints). Если чего-то нет в моём предложении — спроси у меня."

> [!example] Trade-off challenge
> "Вот моя матрица [...]. Будь интервьюером и атакуй 3 самых слабых выбора. Я отвечаю, ты говоришь убедительно или нет."

## Quiz
[[quiz]]

## Anki
[[anki]] — deck `DE::Phase11::SystemDesign`.

## External repos
[[external-repos]]

## Project artifact
В `retail-360-data-platform`:
- `docs/architecture/requirements.md`
- `docs/architecture/architecture-matrix.md`
- `docs/architecture/c4-context.excalidraw.md`
- `docs/architecture/c4-containers.excalidraw.md`
- `docs/architecture/decisions-to-document.md` (TODO list для L11-02 ADRs)

## Exit criteria
- [ ] Requirements структурированы как F/NFR/C, все пронумерованы.
- [ ] Architecture matrix содержит ≥20 строк (по компонентам).
- [ ] C4 Level 1 + Level 2 нарисованы.
- [ ] Идентифицированы 5 ключевых решений для ADRs.
- [ ] Каждое решение в матрице имеет trade-off justification.

## Spaced repetition
- **D1:** возьми чужой capstone (см. external-repos) и попробуй извлечь его requirements матрицу обратно.
- **D7:** проведи mock-defense сам с собой: озвучь 5 решений вслух за 5 минут.
- **D30:** обнови матрицу — что бы изменил после Phase 11 уроков.
