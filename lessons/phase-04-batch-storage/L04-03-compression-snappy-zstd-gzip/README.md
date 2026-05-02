---
lesson_code: L04-03
phase: 4
order: 3
title: Compression — snappy, zstd, gzip
duration_hours: 1
prerequisites: [L04-02]
project: P6
artifacts: [compression.md]
tags: [compression, parquet, snappy, zstd, gzip]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Compression — единственная storage decision, влияющая на cost (×3–5 disk savings) и speed (CPU vs IO). Snappy — default fast. zstd — лучший ratio с приемлемым CPU. gzip — старый, медленный, не используй для analytics.

## Outcomes
- Бенчмаркаешь snappy/zstd/gzip на Retail 360 orders.
- Понимаешь когда CPU bound (small data, fast SSD) vs IO bound (large data, S3).
- Выбираешь zstd для archive, snappy для hot.

## Prerequisites
- [[L04-02-csv-parquet-orc-benchmark|L04-02]].

## Концепт

> [!abstract] Mental model
> Compression — trade-off CPU vs IO. Если CPU дешёвый (Spark cluster), а IO дорогой (S3 reads $/GB) → жми сильнее. Если query latency критична на local SSD → жми меньше.

### Сравнение

| Codec | Ratio (Retail orders) | Write CPU | Read CPU | Use case |
|---|---|---|---|---|
| none | 1.0× | 0 | 0 | rarely |
| snappy | ~3× | low | very low | hot analytics (default) |
| gzip | ~4× | high | medium | legacy, archive |
| zstd-3 | ~4× | medium | low | balanced (Spark default 3.2+) |
| zstd-9 | ~5× | high | low | cold archive |
| brotli | ~5× | very high | medium | rarely (web) |

### Rule of thumb
- **Hot zone** (queries часто, data <1 TB): snappy.
- **Warm/cold zone** (раз в неделю, ×TB): zstd-3 or zstd-9.
- **Bronze в S3**: zstd-3 — экономит storage cost при near-snappy read speed.

## Шаги
1. `make bench` запустит compression matrix на 1M orders.
2. Сравни ratio + read latency.
3. Замени Parquet writer в pipeline на zstd, измерь cost delta.

> [!warning] Сценарий
> S3 bucket: 50 TB Parquet snappy. Финансы просят -30% storage cost. Что делаешь?

> [!success]- Разбор
> Re-write to zstd-9. Ratio с ~3× до ~5× → ~40% saving. Read CPU незначительно выше. Write — one-time job. Backfill через Spark/DuckDB. Document в ADR.

## Quiz
[[L04-03-compression-snappy-zstd-gzip/quiz|Quiz]]

## Anki
[[L04-03-compression-snappy-zstd-gzip/anki.csv|anki.csv]]

## External repos
[[L04-03-compression-snappy-zstd-gzip/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `docs/storage/compression.md` с numbers.

## Exit criteria
- [ ] Бенчмарк matrix на 1M orders с измерёнными ratio + read time.
- [ ] Документ с recommendation per zone (raw/bronze/silver).

## Spaced repetition
- D7: snappy vs zstd-3 — когда что.
- D30: какие codec'и поддерживает Athena.
