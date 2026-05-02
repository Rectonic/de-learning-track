# Sandbox — L02-02

## Файлы
- `templates/manifest.py` — Manifest dataclass + read/write/lock.
- `templates/atomic_writer.py` — write_atomic через temp + rename.
- `templates/run_with_manifest.py` — обёртка с idempotent shortcut.
- `templates/test_manifest.py` — повторный запуск даёт тот же state.
- `exercises/01-rerun-without-duplicates.md` — упражнение.

## Запуск
```bash
pytest templates/test_manifest.py -v
mypy templates/ --strict
```
