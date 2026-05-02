---
lesson_code: L03-02
phase: 3
order: 2
title: Docker Compose — app + Postgres + MinIO
duration_hours: 2
prerequisites: [L03-01]
project: P12
artifacts: [compose.yml, healthchecks, named volumes]
tags: [docker, compose, postgres, minio, healthcheck]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Pipeline в Docker — половина дела. Pipeline + БД + объектное хранилище за одной командой `make up` — вот production-grade dev workflow. Этот урок: compose файл с тремя сервисами, healthchecks (приложение ждёт пока Postgres готов), named volumes для persistence, разделение `compose.yml` + `compose.override.yml`.

## Outcomes
- Поднимаешь app+Postgres+MinIO одной командой за <30 секунд.
- Используешь `depends_on` с `condition: service_healthy`.
- Хранишь данные в named volumes (не в anonymous).
- Создаёшь network для service-to-service связи по hostname.
- Понимаешь разницу `compose.yml` vs `compose.override.yml` для local-only оверрайдов.

## Prerequisites
- [[L03-01-dockerfile-best-practices|L03-01]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 3.

## Концепт

> [!abstract] Mental model
> compose — это декларативный stack: какие сервисы (containers) запустить, как они общаются (network), где хранят state (volumes). Каждый сервис — отдельный image. Compose не для production оркестрации (там k8s), но для **dev environment** — стандарт.

### Healthcheck pattern

Без healthcheck `depends_on: [db]` означает «db process started», не «db ready to accept queries». Приложение стартует, ловит `Connection refused`, падает.

```yaml
services:
  postgres:
    image: postgres:16
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "postgres"]
      interval: 5s
      timeout: 3s
      retries: 10
  app:
    depends_on:
      postgres:
        condition: service_healthy
```

### Named volumes vs bind mounts

- **Named volume** (`postgres_data:/var/lib/postgresql/data`): managed by Docker, переживает `down`, чистится `down -v`.
- **Bind mount** (`./src:/app/src`): синхронизация с host, для dev-loop.
- **Anonymous volume**: по умолчанию когда указал только target — теряется неконтролируемо. **Не используй.**

### compose.override.yml

`compose.yml` — общий, в git. `compose.override.yml` — local-only оверрайды (debug ports, volumes mounted с твоего ноута), в `.gitignore`. Compose автоматически мержит.

### Networks

По умолчанию compose создаёт сеть `<project>_default`. Сервисы видят друг друга по имени: `postgres://postgres:5432/...` (не `localhost`!).

## Шаги
1. `templates/compose.yml` — 3 сервиса.
2. `make up` (через alias) → ждём health.
3. Проверь: app может connect к Postgres, прочитать MinIO bucket.
4. `docker compose down` — keeps data, `docker compose down -v` — wipe.

## Interactive scenario

> [!warning] Scenario
> Запускаешь `docker compose up`. App в логах: `psycopg2.OperationalError: connection refused`. Postgres стартует 5 секунд, app сразу пробует connect. Что добавить?

> [!success]- Разбор
> Healthcheck для postgres + `depends_on: postgres: condition: service_healthy` для app. Без `service_healthy` — `depends_on` ждёт только process start, не readiness. Альтернатива: retry в коде — но healthcheck чище.

## AI prompts

> [!example] Compose review
> «Вот мой compose.yml. Проверь: healthchecks для всех stateful сервисов? Volumes named? Networks named? Secrets не в env? Что улучшить?»

## Quiz
[[L03-02-docker-compose-app-postgres-minio/quiz|Quiz: 7 вопросов]]

## Anki
[[L03-02-docker-compose-app-postgres-minio/anki.csv|anki.csv]]

## External repos
[[L03-02-docker-compose-app-postgres-minio/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `compose.yml` (Postgres + MinIO + app), `compose.override.yml.example`. `make up`/`down` обвёртки.

## Exit criteria
- [ ] `docker compose up -d` поднимает 3 сервиса.
- [ ] Healthchecks для Postgres и MinIO.
- [ ] Named volumes; data переживает restart.
- [ ] App ходит в Postgres по hostname `postgres`.
- [ ] `docker compose down -v` чистит без residue.

## Spaced repetition
- D1: depends_on без healthcheck — что не так.
- D7: named vs anonymous volume.
- D30: на ревью compose.yml — где anonymous volume?
