# ADR-0003: Named volumes для всех stateful сервисов

Date: 2026-04-28
Status: Accepted

## Context

Нужно решить, как хранить state для Postgres и MinIO в dev окружении (compose.yml). Варианты:

1. Named volume (`postgres_data:/var/lib/postgresql/data`).
2. Bind mount с папки на host (`./data/postgres:/var/lib/postgresql/data`).
3. Anonymous volume (без имени).

Платформы разработчиков: macOS (M-series), Linux, WSL.

## Decision

Использовать **named volumes** для Postgres и MinIO data.

Bind mount только для:
- read-only mount исходного кода в dev (`./src:/app/src:ro`).
- read-only mount seed datasets (`./data/seed:/app/seed:ro`).

## Consequences

**+** Performance: на macOS/WSL bind mount даёт I/O penalty 2-3x, named volume лежит в Linux VM напрямую.
**+** Portability: одинаково работает на любой OS.
**+** Volume lifecycle отделён от рабочей директории — `git clean -fdx` не вытирает БД.
**−** Backup сложнее: нужно `docker run --rm -v postgres_data:/data alpine tar -czf - /data > backup.tgz`, а не tar папки.
**−** `docker volume prune` после долгого простоя может удалить — добавить readme/runbook про это.

## Related

- ADR-0004 (networks).
