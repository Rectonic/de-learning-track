---
lesson_code: L03-01
phase: 3
order: 1
title: Dockerfile best practices
duration_hours: 2
prerequisites: [L02-08]
project: P12
artifacts: [Dockerfile, .dockerignore, image <100MB]
tags: [docker, dockerfile, multi-stage, image-size]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> «Я установил Python и pyspark локально» — это не reproducible. Docker делает окружение **артефактом**: тот же image у тебя, на CI и в production. Этот урок — best practices Dockerfile, которые оставляют image маленьким, build быстрым, и не таскают секреты в layers.

## Outcomes
- Пишешь multi-stage Dockerfile для Python ingestion job (~80MB final image).
- Используешь `.dockerignore` для уменьшения context.
- Понимаешь layer caching: какой порядок инструкций оптимален.
- Не запускаешь image от root — `USER appuser`.
- Используешь `--mount=type=cache` для pip cache в BuildKit.
- Проверяешь image через `docker scout`/`trivy` на CVE.

## Prerequisites
- [[L02-08-cli-typer|L02-08]] — есть CLI для контейнеризации.

## Map к каркасу
- [[01_COURSE_MAP]] Phase 3.

## Концепт

> [!abstract] Mental model
> Docker image = слои файловой системы, объединённые union mount-ом. Каждый `RUN`, `COPY`, `ADD` — новый слой. Слои **immutable** и **cacheable**: меняется одна строчка — пересобирается этот слой и все после. Поэтому **порядок инструкций** = производительность build.

### Правило 1: stable → unstable

```dockerfile
# Stable (редко меняется)
FROM python:3.12-slim AS base
RUN apt-get update && apt-get install -y --no-install-recommends gcc

# Less stable (зависимости меняются изредка)
COPY pyproject.toml uv.lock ./
RUN pip install --no-deps -r requirements.txt

# Most unstable (код меняется на каждый commit)
COPY src/ /app/src/
```

Каждое изменение `src/` не пересобирает pip install.

### Правило 2: multi-stage

```dockerfile
FROM python:3.12 AS builder
RUN pip install --target=/install package1 package2

FROM python:3.12-slim AS runtime
COPY --from=builder /install /usr/local/lib/python3.12/site-packages
COPY src/ /app/src/
```

Build-time deps (gcc, headers) в builder. Runtime — slim image без них. Size 1.2GB → 120MB.

### Правило 3: не root

```dockerfile
RUN useradd -u 1000 -m appuser
USER appuser
```

Если уязвимость в зависимости позволит execute code — она будет в контексте `appuser`, не root. Container escape сложнее.

### Правило 4: .dockerignore

Без него `COPY . /app` тянет `.git/`, `__pycache__/`, `data/`, `node_modules/` — context жирный, build долгий.

```
.git
.venv
__pycache__
*.pyc
data/
.env
.pytest_cache
```

### Правило 5: pin versions

`FROM python:3.12-slim` — может «уехать» с минорной версии. Production: `FROM python:3.12.5-slim-bookworm` или sha digest.

### Правило 6: один процесс на контейнер

Не запускай и web, и cron, и DB в одном image. Один image = одна ответственность. Composition — через `docker-compose`.

## Шаги
1. `templates/Dockerfile` — multi-stage build для retail360 CLI.
2. `templates/.dockerignore` — что не тащить в context.
3. `docker build -t retail360 .` → проверь size (`docker images retail360`).
4. `docker run retail360 ingest orders --since=2026-04-28T00:00:00 --dry-run` — работает.
5. `docker scout cves retail360` (или `trivy image retail360`) — без HIGH/CRITICAL.

## Interactive scenario

> [!warning] Scenario
> Image `retail360:latest` весит 1.4GB. CI билд 8 минут. `docker history` показывает один слой 800MB с `pip install`. Что делать?

> [!success]- Разбор
> Multi-stage build: builder с full Python image + gcc + dev headers, runtime — slim без compile-tools. Также проверь, не хранится ли pip wheel cache в финальном image (`pip install --no-cache-dir`). Цель — <150MB. CI время сократится в 3 раза за счёт layer cache.

## AI prompts

> [!example] Dockerfile review
> «Вот мой Dockerfile. Перечисли по пунктам что не оптимально (image size, cache, security). Для каждого предложи фикс с объяснением.»

## Quiz
[[L03-01-dockerfile-best-practices/quiz|Quiz: 7 вопросов]]

## Anki
[[L03-01-dockerfile-best-practices/anki.csv|anki.csv]]

## External repos
[[L03-01-dockerfile-best-practices/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `Dockerfile`, `.dockerignore`. Image публикуется в GHCR через workflow из L03-05.

## Exit criteria
- [ ] Multi-stage Dockerfile.
- [ ] `.dockerignore` минимизирует context.
- [ ] `USER appuser` в финальной стадии.
- [ ] Image size <150MB.
- [ ] `docker scout` / `trivy` без HIGH/CRITICAL.

## Spaced repetition
- D1: layer caching правило.
- D7: multi-stage benefit.
- D30: на ревью Dockerfile — порядок инструкций?
