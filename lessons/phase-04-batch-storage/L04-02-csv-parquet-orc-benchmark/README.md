---
lesson_code: L04-02
phase: 4
order: 2
title: CSV vs Parquet vs ORC benchmark
duration_hours: 2
prerequisites: [L02-07]
project: P6
artifacts: [csv-vs-parquet.md]
tags: [parquet, orc, csv, columnar, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Выбор формата файла — самое impactful storage decision. CSV: human-readable, slow, no schema. Parquet/ORC: columnar, schema embedded, ×10–50 быстрее на analytical queries. Бенчмарк своими руками — единственный способ перестать спорить с senior.

## Outcomes
- Запускаешь identical query на CSV/Parquet/ORC, сравниваешь время + размер.
- Понимаешь зачем columnar формат для analytical workloads (column pruning, dictionary encoding, RLE).
- Видишь когда CSV всё ещё уместен (ingestion landing, exports).
- Отвечаешь почему Parquet de facto в data lake.

## Prerequisites
- [[L02-07-csv-parquet-pyarrow|L02-07]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 4.

## Концепт

> [!abstract] Mental model
> Row-based (CSV, JSON, Avro): для each row все cols вместе. OLTP-friendly. Columnar (Parquet, ORC): each col physically grouped. OLAP-friendly: читаешь 2 cols из 50 — IO ×25 меньше.

### Trade-offs

| Format | Schema | Splittable | Compression | Predicate pushdown | Use case |
|---|---|---|---|---|---|
| CSV | no | yes | low | no | landing, exchange |
| JSON | semi | line-delimited | low | no | API responses |
| Avro | yes | yes | medium | partial | streaming, schema evolution |
| Parquet | yes | yes | high | full | analytics (de facto) |
| ORC | yes | yes | high | full | Hive ecosystem |

### Эксперимент

Retail 360 orders 1M строк → 3 формата → query: `SELECT order_date, SUM(amount_cents) GROUP BY order_date`.

Ожидаемое (зависит от железа):
- CSV: ~140 MB, 2.5s parse + scan
- Parquet snappy: ~22 MB, 0.18s
- ORC zlib: ~20 MB, 0.20s

## Шаги
1. `make seed` — генерируется 1M orders → CSV/Parquet/ORC.
2. `make bench` — DuckDB query на all three, времена выводятся.
3. Изучи `templates/bench.py`.
4. Заполни `csv-vs-parquet.md` своими цифрами.

> [!warning] Сценарий
> Junior: «давайте всё хранить в JSON, проще debug-ать». Что отвечаешь?

> [!success]- Разбор
> JSON line-delimited работает для streaming/landing, но:
> - размер ×5–10 vs Parquet,
> - нет column pruning (читаешь все cols всегда),
> - parse cost на каждый query.
> Compromise: landing JSON → bronze Parquet. Debug JSON остаётся, analytics быстрый.

## AI prompts

> [!example] Senior review
> «Объясни row-group и column-chunk в Parquet и почему predicate pushdown работает только если данные отсортированы или партицированы по filter column.»

## Quiz
[[L04-02-csv-parquet-orc-benchmark/quiz|Quiz]]

## Anki
[[L04-02-csv-parquet-orc-benchmark/anki.csv|anki.csv]]

## External repos
[[L04-02-csv-parquet-orc-benchmark/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `docs/storage/csv-vs-parquet.md` с цифрами.

## Exit criteria
- [ ] 1M rows записаны в 3 форматах.
- [ ] DuckDB query × 3 прогона на каждом формате, медиана зафиксирована.
- [ ] Размер на диске измерен (`du -sh`).
- [ ] Markdown с выводами: когда CSV vs Parquet vs ORC.

## Spaced repetition
- D7: почему column pruning невозможен в CSV.
- D30: snappy vs zstd на retail 360 orders — кто короче, кто быстрее.
