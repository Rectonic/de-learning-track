---
lesson_code: L04-01
phase: 4
order: 1
title: Raw immutable zone и manifest layout
duration_hours: 1.5
prerequisites: [L02-02, L02-07]
project: P6
artifacts: [raw/, manifest schema]
tags: [raw-zone, manifest, immutability, medallion, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Raw zone — это «сырой архив» данных как они пришли. Если он immutable (write-once, never overwrite), backfill становится тривиальным: хочешь пересчитать bronze/silver/gold — берёшь те же raw файлы. Если raw mutable — каждый bug в pipeline становится permanent data loss.

## Outcomes
- Раскладываешь файлы по medallion-структуре: `raw/source=<>/dataset=<>/ingested_date=YYYY-MM-DD/`.
- Пишешь manifest для каждого ingestion run с метаданными (rows, bytes, sha256, source, range).
- Понимаешь почему raw — append-only и immutable, и какие операции запрещены (DELETE/UPDATE/OVERWRITE).
- Используешь manifest для idempotent re-run и audit trail.

## Prerequisites
- [[L02-02-idempotency-and-manifest|L02-02]] — manifest pattern.
- [[L02-07-csv-parquet-pyarrow|L02-07]] — Parquet IO.

## Map к каркасу
- [[01_COURSE_MAP]] Phase 4.
- [[02_PROJECT_CATALOG]] P6 Lakehouse foundation.

## Концепт

> [!abstract] Mental model
> Raw zone — single source of truth. Bronze/silver/gold — derived. Если можешь восстановить bronze из raw — pipeline идемпотентен. Manifest = «accounting log» для каждого run: что пришло, сколько, откуда, когда.

### Layout

```
raw/
  source=stripe/
    dataset=charges/
      ingested_date=2026-04-28/
        run_id=20260428T0900_abc123/
          part-000.parquet
          part-001.parquet
          _MANIFEST.json
  source=postgres_replica/
    dataset=orders/
      ingested_date=2026-04-28/
        run_id=20260428T1100_def456/
          part-000.parquet
          _MANIFEST.json
```

### Правила
1. **Immutable.** Файлы внутри `run_id=` никогда не перезаписываются. Если bug — новый `run_id`, старый остаётся как audit.
2. **Atomic writes.** Сначала `*.tmp`, потом `os.replace` (см. L02-07).
3. **Manifest at the end.** `_MANIFEST.json` пишется только после всех part-files. Его наличие = «run committed».
4. **Hive-style partition keys.** `key=value` — DuckDB/Athena/Spark подхватывают автоматически.

### Manifest schema

```json
{
  "run_id": "20260428T0900_abc123",
  "source": "stripe",
  "dataset": "charges",
  "ingested_at": "2026-04-28T09:00:12Z",
  "logical_window": {"from": "2026-04-27T00:00:00Z", "to": "2026-04-28T00:00:00Z"},
  "row_count": 18432,
  "byte_count": 2934811,
  "files": [
    {"path": "part-000.parquet", "rows": 18432, "bytes": 2934811, "sha256": "..."}
  ],
  "schema_version": 3,
  "tool_version": "retail360@1.4.0",
  "status": "committed"
}
```

## Шаги
1. Запусти sandbox — `make up && make seed` создаст `raw/` структуру.
2. Прочитай `templates/raw_writer.py` — как atomic write + manifest.
3. Запусти `make run` — генерируется fresh batch, появляется новый `run_id=`.
4. Попробуй `make run` ещё раз — новый run_id, старые остаются.
5. Открой DuckDB: `SELECT * FROM read_parquet('raw/source=stripe/**/*.parquet', hive_partitioning=true)`.

> [!warning] Сценарий
> Bug в схеме: вчерашний raw run записал `amount` как string. Что делаешь?

> [!success]- Разбор
> Raw зону НЕ трогаешь. Тот run остаётся как audit. Фиксишь bronze stage: добавляешь cast string→decimal. Манифест ингеста + downstream patch = full traceability. Если raw перезаписать — потеряешь evidence для post-mortem.

## AI prompts

> [!example] Socratic
> «Почему raw zone должен быть immutable? Назови 3 сценария, где mutable raw зона приведёт к data loss.»

## Quiz
[[L04-01-raw-immutable-zone-manifest/quiz|Quiz]]

## Anki
[[L04-01-raw-immutable-zone-manifest/anki.csv|anki.csv]]

## External repos
[[L04-01-raw-immutable-zone-manifest/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `raw/` директория с manifest schema + `src/retail360/raw/writer.py`.

## Exit criteria
- [ ] Layout `raw/source=/dataset=/ingested_date=/run_id=/` соблюдён.
- [ ] Manifest пишется atomic (last write).
- [ ] DuckDB читает с `hive_partitioning=true`.
- [ ] Re-run создаёт новый run_id, старый не trogается.

## Spaced repetition
- D7: что лежит в `_MANIFEST.json` и зачем.
- D30: восстанови bronze из raw без re-fetch.
