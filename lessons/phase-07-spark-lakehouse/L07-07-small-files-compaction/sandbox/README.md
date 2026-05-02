# Sandbox — L07-07

```bash
python templates/compact_files.py
```

Скрипт:
- Генерирует партицию `event_date=2026-04-15` из 200 мелких файлов (avg ~5KB).
- Замеряет read time + file count.
- Запускает compaction → 4 файла.
- Повторяет замер.

## Acceptance

- [ ] BEFORE: `files=200`, `avg_kb` < 10.
- [ ] AFTER: `files=4`, `avg_kb` >> 100.
- [ ] read_seconds AFTER < BEFORE (на достаточно крупных датасетах).
- [ ] Понимаешь, как `repartition(N)` + `mode("overwrite")` дают idempotent compaction.
