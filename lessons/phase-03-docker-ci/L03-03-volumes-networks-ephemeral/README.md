---
lesson_code: L03-03
phase: 3
order: 3
title: Volumes, networks, ephemeral state
duration_hours: 1.5
prerequisites: [L03-02]
project: P12
artifacts: [ADR-volumes.md, network architecture]
tags: [docker, volumes, networks, persistence]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Container — ephemeral по design. Pipeline'у нужен state: данные, БД, артефакты build. Volumes — единственный правильный способ. Networks — то, как контейнеры разговаривают. Этот урок проводит границы: что persistent, что ephemeral, кто к кому ходит.

## Outcomes
- Различаешь named volumes / bind mounts / tmpfs.
- Понимаешь default vs custom networks; isolation между ними.
- Используешь ADR (architecture decision record) чтобы зафиксировать решения.
- Знаешь где state живёт у Postgres, MinIO, app, и почему.

## Prerequisites
- [[L03-02-docker-compose-app-postgres-minio|L03-02]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 3.

## Концепт

> [!abstract] Mental model
> Container = stateless image + writable layer (теряется при `docker rm`). State кладётся **за пределы** writable layer:
> - **named volume** — managed Docker, переживает restart, локально на host (`/var/lib/docker/volumes/...`).
> - **bind mount** — путь на host, для dev (синхронизация с твоим репо).
> - **tmpfs** — RAM, для секретов в runtime.

### Networks

- **bridge** (default) — каждый compose проект свой network, contained.
- **host** — контейнер использует host network stack, теряет isolation. Не используй без причин.
- **custom** — multiple networks для multi-stack setup (frontend network + backend network).

В compose: каждый project автоматически свой `bridge` network. Сервисы видят друг друга по имени. Между проектами — нет (по умолчанию).

### ADR pattern

Architectural Decision Record — короткий markdown документ:
```
# ADR-0003: использовать named volumes для Postgres data

## Context
Tech-lead спросил, почему bind mount, а не named volume.

## Decision
Named volume `postgres_data`. На WSL/macOS bind mount даёт I/O penalty.

## Consequences
+ Performance в 2-3x быстрее writes.
+ Не зависит от OS host-а.
- Backup: docker volume export, не просто tar папки.
```

Один ADR — одно решение. Хранится в `docs/adr/`.

## Шаги
1. Прочитай `docker volume ls` после `compose up`.
2. Сделай `docker volume inspect <name>` — где лежит на диске.
3. Напиши `docs/adr/0003-volumes.md` для своего проекта.

## Quiz
[[L03-03-volumes-networks-ephemeral/quiz|Quiz]]

## Anki
[[L03-03-volumes-networks-ephemeral/anki.csv|anki.csv]]

## External repos
[[L03-03-volumes-networks-ephemeral/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/docs/adr/`: ADR про volumes, ADR про networks.

## Exit criteria
- [ ] ADR-0003 (volumes) написан.
- [ ] ADR-0004 (networks) написан.
- [ ] Понимаешь, что в проекте persistent, что ephemeral.

## Spaced repetition
- D7: где named volume лежит на диске.
- D30: на code review — какой тип volume и почему.
