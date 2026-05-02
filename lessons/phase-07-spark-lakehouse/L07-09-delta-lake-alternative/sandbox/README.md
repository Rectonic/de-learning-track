# Sandbox — L07-09

```bash
python templates/delta_demo.py
```

Скрипт пишет в `/tmp/retail360-spark/delta-lab/orders/`. Изучи `_delta_log/`:
- `00000000000000000000.json` — version 0 (CREATE TABLE).
- `00000000000000000001.json` — version 1 (initial INSERT).
- `00000000000000000002.json` — MERGE (added + removed files).
- `00000000000000000003.json` — TBLPROPERTIES change (enableChangeDataFeed).
- `00000000000000000004.json` — second INSERT (CDF capture).

Если бы было 10+ commits — увидел бы `*.checkpoint.parquet`.

## Acceptance

- [ ] `DESCRIBE HISTORY` показывает 5+ операций.
- [ ] `table_changes(3, 4)` возвращает строки с `_change_type=insert`.
- [ ] `OPTIMIZE ZORDER` выполнился без ошибок.
- [ ] Time travel в version 1 возвращает 3 строки.
- [ ] Сравнил с Iceberg sandbox (L07-08): metadata layout совершенно другой.
