---
lesson_code: L09-08
phase: 9
order: 8
title: MWAA vs EMR Serverless — ADR обзор
duration_hours: 2
prerequisites: [L09-04]
project: P12
artifacts: [mwaa-vs-self-host-adr.md, emr-vs-glue-adr.md]
tags: [mwaa, emr-serverless, glue, airflow, adr, aws, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> На AWS три способа запускать Spark/Airflow: managed (MWAA, EMR Serverless, Glue), self-host на EC2/EKS, и hybrid (Astro + S3). Этот урок — **system design** разбор: какие критерии, какие cost, когда что выбрать. Артефакт — **два ADR** (Airflow choice + Spark/ETL choice), которые ты вставишь в P12 capstone.

## Outcomes

После урока ты можешь:
1. Сравнить MWAA / Astronomer Cloud / Astronomer self-host / Airflow на EC2/EKS.
2. Сравнить Glue Jobs / EMR Serverless / EMR on EC2 / EKS Spark Operator.
3. Назвать TCO критерии: cost, ops overhead, время cold start, lock-in.
4. Написать ADR с трейдоффами и явным «no decision» для премaturных вопросов.

## Prerequisites

- [[L09-04-terraform-glue-athena|L09-04]] — Glue API.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 9.
- `02_PROJECT_CATALOG.md` → P4 orchestration + P7 Spark batch.

## Концепт

> [!abstract] Mental model
> «Managed vs self-host» — не «лучше vs хуже», а «дороже compute vs дешевле compute + ops». Для DE на 12-18 мес learning + small team — managed обычно правильный default. Lock-in платой за: меньше работы на ops, predictable SLA, готовая интеграция с IAM/CloudWatch/VPC.

### Airflow на AWS — варианты

| Вариант | Cost (S env) | Cold start | Pros | Cons |
|---|---|---|---|---|
| **MWAA** (Amazon Managed Workflows for Apache Airflow) | ~$0.49/час env (mw1.small) ≈ $360/мес base + workers | ~5 мин deploy | AWS-native, IAM integration, KMS, VPC | Дорого; Airflow версии обновляются с lag |
| **Astronomer Cloud** | $0.10/task-hour, free up to 5h/мес | seconds | Best DX, latest Airflow versions | SaaS, данные через managed |
| **Astronomer Self-host** | EC2 + EKS cost | минуты | Full control | Ты на on-call по Airflow |
| **EC2 + Astro CLI** | $30–60/мес t3.medium | минуты | Простейший learning setup | One node = single point of failure |
| **EKS + Helm** | EKS $73/мес + workers | минуты | k8s-native, scale | Сложно для small team, k8s expertise |

Для retail360 learning путь:
- **Сейчас:** EC2 + Astro CLI (Phase 06).
- **Если capstone готов к продакшену:** MWAA mw1.small или Astronomer Cloud (free tier).
- **Когда команда > 5 инженеров и > 100 DAG'ов:** EKS + Helm.

### Spark / batch ETL варианты

| Вариант | Cost model | Pros | Cons |
|---|---|---|---|
| **Glue Jobs** | $0.44/DPU-hour, billed per second min 1m | Serverless, IAM/Catalog native | DPU непростой unit, медленные cold starts (1-2 мин), Glue runtime lag версий |
| **EMR Serverless** | $0.052816/vCPU-час + $0.0057991/GB-час | True Spark, faster cold start чем Glue, версии latest | More configs, Catalog требует glue-data-catalog в SparkSession |
| **EMR on EC2** | EC2 cost | Best perf, любые конфиги | Cluster management overhead |
| **EKS Spark Operator** | EKS + worker EC2 | k8s-native | Сложность EKS + Spark debugging |
| **AWS Lambda** для micro-batch | $0.20/M req | Tiny ETL OK | 15 min limit, 10 GB memory cap |

Decision rule (грубо):
- **< 5 GB обработка, регулярная** → Glue Job или Lambda.
- **10–500 GB, нужны Spark optimisation** → EMR Serverless.
- **TB-scale, кастомные tunings** → EMR on EC2 (или Databricks).
- **K8s-native team** → EKS Spark Operator.

### Когда Glue, когда EMR Serverless

| Критерий | Glue | EMR Serverless |
|---|---|---|
| Catalog integration | native | через config |
| Iceberg/Delta | через extra jars | через extra jars (но Spark version flexibility) |
| Cold start | 1-2 мин | <1 мин (preinitialized capacity) |
| Pricing | DPU-hours | vCPU-час + GB-час (более прозрачно) |
| Spark version | Glue version (lag) | latest Spark releases |
| Streaming | да, Glue Streaming Jobs | да |
| Custom python deps | через job parameters | через image |

**Правило:** если Spark explain plan важен → EMR Serverless. Если просто «прочитай Parquet, MERGE» → Glue OK.

### TCO checklist

1. **Compute** ($/час).
2. **Storage** (см. L09-07).
3. **Data transfer** (egress, NAT, cross-region).
4. **Ops time** (часы/неделю на debugging/upgrades). Часто > compute.
5. **Lock-in tax** — при миграции куда уходят config файлы, IAM policies, monitoring dashboards.
6. **Hire-ability** — Airflow на EC2 ищется проще, чем EKS Spark Operator.

### ADR template (выдержка)

```
# ADR-0014: Orchestration platform choice

## Status: Accepted (2026-Q3)

## Context
- Команда 1 человек (один engineer + AI assistant).
- 5–10 DAG'ов, ежедневные runs.
- Бюджет $50/мес AWS.
- Capstone должен быть demonstrable «production-style» в 12-18 мес.

## Decision: Astronomer Cloud free tier (5h/мес).
- Free для 1-5h/мес workers.
- Best DX, latest Airflow.
- При перерасте — миграция на MWAA mw1.small.

## Consequences
+ Zero ops time
+ Готов demo-ready пайплайн
- Lock-in на Astro UI/Helm чарты — но DAG'и переносимы

## Alternatives rejected
- MWAA mw1.small — $360/мес base даже на idle.
- EC2 + Astro CLI — есть, но single point of failure для capstone demo.
- EKS — сложность ради сложности на этом stage.

## Trigger to revisit
- Активные task hours > 5 в месяц
- Командные DAG'и (>3 авторов)
```

## Шаги

1. Сравни 5 Airflow вариантов по 3 критериям (cost / ops / lock-in).
2. Сравни 5 Spark вариантов по тем же критериям.
3. Напиши **два ADR** в `adr/0013-orchestration.md` и `adr/0014-batch-compute.md`.
4. Проверь, что каждый ADR содержит «trigger to revisit».

## Interactive scenario

> [!warning] Ситуация
> Manager на ревью спрашивает: «Почему ты выбрал EMR Serverless, а не Glue?». У тебя 30 секунд.

> [!success]- Разбор
> «Три причины:
> 1. **Spark explainability** — Glue Spark version lag, я хочу latest для Iceberg compaction.
> 2. **Pricing transparency** — vCPU + memory дольше предсказуемее, чем DPU.
> 3. **Cold start** на pre-initialized capacity <30s, у Glue — 1-2 мин.
> Trade-off: Glue был бы проще на Catalog integration. Я закладываю один extra config block в SparkSession для glue-catalog. Acceptable.»

## AI prompts

> [!example] ADR generator
> "Помоги написать ADR-0013 «Orchestration platform». Контекст: 1 engineer, 5-10 DAG'ов daily, бюджет $50/мес. Сравни MWAA / Astronomer Cloud / EC2+Astro / EKS. Decision + 3 alternatives rejected с причинами + trigger to revisit."

> [!example] Cost prediction
> "У меня pipeline: 30 минут Spark Job ежедневно, обрабатывает 50 GB Parquet. Прикинь monthly cost для Glue vs EMR Serverless vs EMR on EC2 m5.xlarge spot. Что включено в cost (compute, storage scratch, network)?"

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
adr/0013-orchestration.md
adr/0014-batch-compute.md
```

## Exit criteria

- [ ] Два ADR написаны (orchestration + Spark/ETL).
- [ ] Каждый содержит: Status, Context, Decision, Alternatives rejected с reasoning, Consequences, Trigger to revisit.
- [ ] Можешь объяснить разницу MWAA vs Astronomer Cloud vs self-host.
- [ ] Можешь объяснить разницу Glue vs EMR Serverless vs EMR on EC2.

## Spaced repetition

- D1: повторить decision rule «<5GB → Glue, 10-500GB → EMR Serverless, TB → EMR EC2».
- D7: пересмотреть ADR с актуальным AWS pricing.
- D30: дописать ADR-0015 для streaming compute (Kinesis / MSK / self-host Kafka).
