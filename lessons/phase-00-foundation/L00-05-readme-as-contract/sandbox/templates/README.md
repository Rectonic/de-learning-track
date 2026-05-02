# Retail 360 — Data Platform

> One-line tagline: что делает проект и для кого. *Например: «Унифицированная платформа клиентских данных для маркетинга и продуктовой аналитики».*

![CI](https://github.com/USER/REPO/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Why this exists

2–3 предложения. Какую проблему решаем, для кого, в каком контексте.
*Пример: «До этого проекта данные о клиентах были разбросаны по 4 источникам — Stripe, Postgres-приложения, Salesforce, Google Analytics. Маркетинг тратил полдня на каждый отчёт. Retail 360 объединяет их в единую модель и даёт аналитикам и маркетингу один источник правды.»*

## Quick start

Требования: Docker Desktop, Python 3.11+, [uv](https://docs.astral.sh/uv/) installed.

```bash
git clone https://github.com/USER/retail-360-data-platform
cd retail-360-data-platform
make install            # uv sync --extra dev
make up                 # postgres + minio локально
make seed               # 1k тестовых строк
make test               # pytest зелёный
```

Дальше: см. `make help`.

## Architecture

```mermaid
flowchart LR
  api[(External APIs)] --> ing[Ingestion CLI]
  ing --> raw[Raw Parquet on MinIO]
  ing --> pg[(Postgres OLTP)]
  raw --> dbt[dbt warehouse]
  pg --> dbt
  dbt --> bi[BI / Metrics]
```

200 слов: жизненный цикл данных. Источники → ingestion → озеро → DWH → BI. Что бронзовый/серебряный/золотой слой, где SLA, где boundary OLTP/OLAP.

## Project structure

```
retail-360-data-platform/
  src/retail360/        # Python CLI: ingestion, validation
  tests/                # pytest: unit + integration
  infra/local/          # docker-compose, sql/, Makefile
  dbt/                  # модели, тесты, snapshots (Phase 05+)
  airflow/              # DAG'и (Phase 06+)
  docs/decisions/       # ADR
  docs/runbooks/        # on-call процедуры (Phase 10+)
```

## Operations

- **Runbooks:** `docs/runbooks/` (см. `00-incident-response.md`).
- **Dashboards:** Grafana http://localhost:3000 (логин в `.env.example`).
- **On-call:** см. `docs/oncall.md`.

## Contributing

1. Conventional Commits (`feat:`, `fix:`, `chore:`...).
2. Pull request → CI должен быть зелёным.
3. Архитектурные решения фиксируются в `docs/decisions/` как ADR.
4. `make ci` локально перед push.

## Decisions

См. `docs/decisions/`. Ключевые ADR:
- ADR-0001: Trunk-based development.
- ADR-0002: Postgres + DuckDB как локальная песочница.
- ADR-0003: Parquet + Hive partitioning в bronze/silver.
