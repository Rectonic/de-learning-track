---
lesson_code: L02-02
phase: 2
order: 2
title: Idempotency и manifest — первое инженерное правило DE
duration_hours: 2
prerequisites: [L02-01]
project: P2
artifacts: [src/retail360/ingestion/manifest.py, tests/test_manifest.py, manifest.schema.json]
tags: [python, idempotency, manifest, retries, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Pipelines падают. Сети дрожат. Airflow ретрайит таску. Если твой код **не идемпотентен** — повторный запуск удваивает данные, ломает downstream метрики, и ты будешь дебажить «почему revenue x2». Идемпотентность — это не «никогда не падать», это «безопасно повторить». Manifest — главный инструмент: он отвечает на вопрос «что я уже сделал успешно?».

## Outcomes

После урока ты можешь:
1. Различать idempotent vs at-least-once vs exactly-once.
2. Спроектировать manifest: что в нём (run_id, timestamps, files, row_count, checksum, status), где он живёт, когда обновляется.
3. Реализовать atomic write через temp file + rename — главную mechanic write-idempotency.
4. Использовать manifest для skip уже выполненной работы.
5. Писать тесты, которые **намеренно** запускают код дважды и проверяют, что состояние то же.

## Prerequisites

- [[L02-01-typing-pathlib-logging]] — типы, pathlib, logger.
- [[L01-09-dedup-patterns]] — dedup как способ компенсировать not-strictly-idempotent ingestion.

## Концепт

> [!abstract] Mental model
> «Idempotent» = `f(f(x)) == f(x)`. Запустить второй раз — то же состояние что после первого. Достигается через два механизма: (1) **deterministic naming** — куда пишем, не зависит от часов сейчас; (2) **atomic ops** — либо весь файл/запись на месте, либо его нет совсем; (3) **manifest** — отдельный файл, который говорит «эта работа уже сделана, можно скипать».

### Anti-pattern: timestamp в имени файла прогона

```python
# Плохо — каждый retry создаёт новый файл, manifest растёт, dedup нужен везде
output = f"orders_{datetime.now().isoformat()}.parquet"
```

### Pattern: deterministic key + atomic rename

```python
# Хорошо — повторный запуск перезаписывает тот же файл
output = data_root / "raw" / "orders" / f"load_date={run_date}" / "orders.parquet"

# Atomic write
tmp = output.with_suffix(".parquet.tmp")
write_parquet(rows, tmp)
tmp.rename(output)  # atomic на одной filesystem
```

### Manifest format

```json
{
  "run_id": "ingest-orders-2026-04-15",
  "table": "orders",
  "partition": {"load_date": "2026-04-15"},
  "started_at": "2026-04-15T10:00:00Z",
  "completed_at": "2026-04-15T10:00:42Z",
  "status": "success",
  "rows_written": 12453,
  "files": [
    {"path": "raw/orders/load_date=2026-04-15/orders.parquet",
     "size_bytes": 1843291,
     "sha256": "ab12...cd34"}
  ],
  "source_state": {
    "watermark_high": "2026-04-15T23:59:59Z",
    "api_call_count": 13
  }
}
```

**Ключевые поля:**
- `run_id` — deterministic, на основе входных параметров (table + partition).
- `status` — `running` / `success` / `failed`.
- `source_state` — для incremental: где остановились, что сохранять между запусками.
- `files[].sha256` — для верификации, что данные не битые.

### Manifest workflow

```
1. Compute run_id = hash(table, partition_keys).
2. Read manifest at f"{run_id}.json" if exists.
   - status == 'success' → skip (idempotent shortcut).
   - status == 'running' → either lock OR force restart, по policy.
   - не существует → continue.
3. Write manifest with status='running'.
4. Do work, write data files atomically.
5. Update manifest with status='success', files, row_count.
```

> [!warning] Пиши manifest ПОСЛЕ данных, не ДО
> Иначе при сбое manifest скажет «success», а данных не будет. Manifest = «I successfully completed». Не «I started».

### Idempotency levels

| Level | Что значит | Как достичь |
|---|---|---|
| **Strict idempotent** | повторный запуск == то же состояние bit-by-bit | deterministic naming + atomic write |
| **Idempotent up to dedup** | повторный запуск может дублировать, но dedup в bronze убирает | manifest + dedup downstream |
| **At-least-once** | повторный запуск гарантированно содержит данные, но возможно лишние | retry + dedup |
| **At-most-once** | повторный запуск может потерять данные | НИКОГДА в DE-pipelines |

**Целься в strict; принимай idempotent up to dedup как fallback.**

### Что **не** делать в коде ingestion

- `INSERT INTO ...` без `ON CONFLICT DO NOTHING` или upsert. Каждый retry удваивает.
- Имена файлов с `datetime.now()`. После rerun манифест растёт, файлы накапливаются.
- Manifest как single global file. Должно быть один-на-партицию или один-на-run.
- Удалять данные перед записью без atomic rename. Если падёт между delete и write — dataset пропал.

## Шаги

1. **`templates/manifest.py`** — Manifest dataclass + read/write/lock helpers.
2. **`templates/atomic_writer.py`** — write_atomic(rows, path) через tmp + rename.
3. **`templates/run_with_manifest.py`** — обёртка, которая читает manifest, скипает, бежит, записывает.
4. **`templates/test_manifest.py`** — тесты на повторный прогон. Запустить дважды, ассертить тот же state.
5. **`exercises/01-rerun-without-duplicates.md`** — упражнение.

## Interactive scenario

> [!warning] Сценарий
> Airflow таска `ingest_orders` упала на 5-й попытке после 4 успешных частичных записей. Каждый attempt уже записал ~3000 строк в один файл `orders_<timestamp>.parquet`. Сейчас в директории 4 файла, всего ~12000 строк. Нужно перезапустить и получить **один** правильный файл.

> [!success]- Решение
> Antipattern `orders_<timestamp>.parquet` — корень проблемы. Шаги fix:
> 1. **Сейчас (cleanup):** удали все 4 partial файла. Manifest показывает `status='running'` без `completed_at` и без полного `rows_written`.
> 2. **Перепиши код:** один deterministic путь `orders.parquet` per partition. Atomic write через `.tmp` + rename. Manifest обновляется только на success.
> 3. **Защита от concurrent:** добавь lock-file или conditional check `manifest.status != 'running'` (в managed system — оптимистичное обновление через etag).
> 4. **Тест на rerun:** в pytest запусти `run_ingest()` дважды, проверь что файл один, размер consistent, manifest ровно один с `status='success'`.

## AI prompts

> [!example] Senior review
> «Вот мой `manifest.py` и `run_with_manifest.py`. Будет ли это idempotent при следующих failure modes: (1) падение между write data и write manifest; (2) одновременный запуск двух копий; (3) частичный disk full. Перечисли 5 рисков с уровнем серьёзности».

## Quiz

→ [[quiz]]

## Anki

→ `anki.csv`. Deck: `DE::Phase02::Python`.

## External repos

→ [[external-repos]]

## Project artifact

`retail-360-data-platform/src/retail360/ingestion/manifest.py` — модуль использует L02-01 baseline (типы, pathlib, logger). Schema в `docs/schemas/manifest.schema.json`.

## Exit criteria

- [ ] Manifest имеет run_id, status, started_at, completed_at, rows_written, files[].
- [ ] Все writes атомарны (tmp + rename).
- [ ] Тест на двойной прогон проходит.
- [ ] Если manifest.status='success' — функция возвращается без работы.

## Spaced repetition

- D1: повтор anti-pattern timestamp в имени.
- D7: возьми любой existing pipeline (если есть) и проверь — идемпотентен ли. Если нет — fix.
- D30: посмотри в свой manifest schema — добавился ли source_state для incremental?
