# Sandbox — L04-06 Backfill window

## Файлы
- `templates/backfill.py` — CLI, idempotent partition overwrite.
- `templates/runbook-template.md` — backfill runbook.

## Run
```bash
python templates/backfill.py run --from 2026-04-01 --to 2026-04-15 --dry-run
python templates/backfill.py run --from 2026-04-01 --to 2026-04-15
```

Проверь mtime соседних партиций (`2026-03-XX`) — должны быть unchanged.
