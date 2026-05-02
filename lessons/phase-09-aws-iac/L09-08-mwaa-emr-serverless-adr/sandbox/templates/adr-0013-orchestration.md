# ADR-0013: Orchestration platform choice

## Status
Accepted — 2026-Q3 (review in 6 months).

## Context
- Команда: 1 engineer (boris) + AI pair-programmer.
- 5–10 DAG'ов, ежедневные runs ~30 минут total compute.
- Бюджет на cloud: $50/мес AWS, готов платить $20/мес за DX.
- Capstone должен быть «production-style» demonstrable за 12–18 мес.
- AWS-only стек, профиль `retail360-dev`.

## Decision
**Astronomer Cloud (free tier, до 5h workers/мес)** для capstone demo.

Локальная разработка — Astro CLI на ноутбуке (см. L06-01). Production deploy через `astro deploy` в Astronomer Cloud.

## Consequences
**Положительные**
- Zero ops time (нет управления runners/scheduler).
- Latest Airflow версии (быстрее upgrade, чем MWAA).
- Free tier покрывает планируемый объём (5 DAG × ~10 min/day = ~25 min/day = ~12.5 h/мес — может перерасти free, но не сильно).
- DAG'и + плагины полностью переносимы.

**Отрицательные / риски**
- Lock-in на Astronomer UI/Helm — приемлемо.
- SaaS — данные читаются из AWS, через managed connection.
- Если перерастём 5h/мес — переход на Astronomer paid (~$50/мес) или MWAA.

## Alternatives rejected

| Вариант | Reason rejected |
|---|---|
| MWAA mw1.small | $360/мес base даже idle — overkill для одного инженера |
| EC2 + Astro CLI self-host | Single point of failure для capstone demo |
| EKS + Helm Airflow | Сложность EKS не оправдана на этом stage |
| Dagster Cloud | Хороший продукт, но Phase 06 уже учит на Airflow — лишняя миграция |
| Self-host Prefect | То же — отлично, но не Airflow stack |

## Trigger to revisit
- Активные task hours > 5 в месяц 2 месяца подряд.
- Появление второго инженера в команде.
- Multi-tenant требование (изоляция projects).
- Strict VPC isolation requirement (e.g. compliance).

## Verification
- DAG из L06-06 (`cosmos_dbt_dag.py`) запущен в Astronomer Cloud free.
- Cost dashboard показывает <5h workers за месяц.
