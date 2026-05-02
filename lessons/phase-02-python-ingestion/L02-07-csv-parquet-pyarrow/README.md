---
lesson_code: L02-07
phase: 2
order: 7
title: CSV/Parquet IO с pyarrow
duration_hours: 1.5
prerequisites: [L02-01]
project: P2
artifacts: [parquet_writer.py, schema.py]
tags: [python, pyarrow, parquet, columnar, io]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> CSV — debug-friendly, но в production без типов, с медленным read и без compression. Parquet — columnar, типизированный, compressed, partition-friendly. В DE 95% bronze/silver хранится в Parquet через **pyarrow**. Этот урок показывает, как писать обоих, читать обратно и проверять схему.

## Outcomes
- Различаешь когда CSV/JSONL уместен, когда — Parquet.
- Пишешь Parquet через `pyarrow.parquet.write_table` с явной schema.
- Используешь `pa.Schema` чтобы зафиксировать типы (не полагаешься на inferring).
- Читаешь Parquet partition-by-partition (`dataset.scanner`), не загружая весь файл.
- Понимаешь row group, dictionary encoding, compression (snappy/zstd).

## Prerequisites
- [[L02-01-typing-pathlib-logging|L02-01]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 2.

## Концепт

> [!abstract] Mental model
> CSV/JSONL — **row-major** строки. Читаешь файл — читаешь все колонки. Parquet — **column-major** + блоки (row groups). Хочешь `SELECT amount FROM orders WHERE country='US'` — сканируешь только колонки `amount` и `country`, и только row groups, где статистика говорит «может содержать US».

### Когда CSV/JSONL

- Debugging (`cat file.jsonl | head` работает).
- Quarantine (произвольная схема).
- Семплы для шеринга с не-DE людьми.
- Source of truth от внешнего вендора.

### Когда Parquet

- Analytics queries (Athena, DuckDB, Spark).
- Anything > 1 MB, что будет читаться повторно.
- Когда нужны типизация + compression + columnar pruning.

### Schema discipline

```python
import pyarrow as pa

orders_schema = pa.schema([
    ("order_id", pa.string()),
    ("customer_id", pa.string()),
    ("amount_cents", pa.int64()),
    ("currency", pa.string()),
    ("ordered_at", pa.timestamp("us", tz="UTC")),
    ("status", pa.string()),
])
```

**Не** `pa.Table.from_pylist(rows)` без schema — pyarrow попытается вывести типы и может ошибиться (особенно с None-ами и mixed types).

### Row groups и compression

- Row group ≈ 128 MB — баланс между metadata overhead и pruning granularity.
- Compression: `snappy` (default, быстро) для горячих данных, `zstd` (level 3) для cold archive — лучше ratio, чуть медленнее.
- Dictionary encoding включён по умолчанию для строк с низкой кардинальностью (статусы, страны).

### Атомарная запись

Используй pattern из L02-02: `tmp.parquet` → `rename(final.parquet)`. Иначе reader может прочитать половину файла.

## Шаги
1. `templates/schema.py` — определения `pa.schema` для всех таблиц.
2. `templates/parquet_writer.py` — `write_parquet(rows, schema, path, compression="snappy")`.
3. `templates/test_parquet.py` — round-trip + проверка схемы после чтения.

## Interactive scenario

> [!warning] Scenario
> Pipeline пишет parquet файлы. На ревью видишь: `pa.Table.from_pylist(rows).write_to(...)`. На прошлой неделе сломалась колонка `paid_at` (ловит `None` если не оплачено) — теперь в одном файле она `null`, в другом `timestamp`. Запрос в Athena падает. Что фиксить?

> [!success]- Разбор
> Schema inferring не стабилен при mixed nulls. Решение: явная `pa.schema` с `pa.timestamp("us", tz="UTC")` для `paid_at` (nullable по default). Тогда даже файлы без paid-events имеют правильную колонку. Backfill сломанных партиций после фикса.

## AI prompts

> [!example] Schema scaffolding
> «Вот pydantic модель X. Сгенерируй эквивалентную `pa.schema(...)`. Где есть Optional — оставь nullable. Datetime → `pa.timestamp("us", tz="UTC")`. Объясни выбор precision (ms vs us).»

## Quiz
[[L02-07-csv-parquet-pyarrow/quiz|Quiz: 7 вопросов]]

## Anki
[[L02-07-csv-parquet-pyarrow/anki.csv|anki.csv]]

## External repos
[[L02-07-csv-parquet-pyarrow/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/src/retail360/io/`: `schemas.py` (pyarrow schemas), `parquet.py` (write/read helpers).

## Exit criteria
- [ ] Все bronze-таблицы имеют explicit `pa.schema`.
- [ ] Writer использует atomic `tmp+rename`.
- [ ] Round-trip тест: пишем 1000 строк → читаем → DataFrame идентичен.
- [ ] Compression выбран осознанно (snappy для горячего, zstd для архива).

## Spaced repetition
- D1: row-major vs column-major.
- D7: схема inferring — почему опасно.
- D30: на ревью parquet-кода — где schema?
