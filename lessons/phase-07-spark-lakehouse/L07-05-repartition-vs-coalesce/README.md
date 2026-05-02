---
lesson_code: L07-05
phase: 7
order: 5
title: Repartition vs coalesce и file sizing
duration_hours: 1.5
prerequisites: [L07-01]
project: P7
artifacts: [coalesce-baseline.py]
tags: [spark, repartition, coalesce, file-sizing, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Spark может писать 200 крошечных Parquet файлов или 1 громадный. Оба плохо. **Правильный размер файла = 128MB-1GB**. `repartition()` и `coalesce()` — два главных инструмента, и они **разные**: один shuffle'ит, другой нет.

## Outcomes

После урока ты можешь:
1. Различать `repartition(N)` и `coalesce(N)` — что shuffle, что нет.
2. Использовать `repartition("col")` для записи partitioned dataset без mess.
3. Решать целевой `N` исходя из размера output (~128MB-1GB на файл).
4. Применять `repartitionByRange` для balanced partition'ов по непрерывной колонке.
5. Читать результат: `df.rdd.getNumPartitions()` + `ls -lh output/`.

## Prerequisites

- [[L07-01-pyspark-dataframe-baseline|L07-01]].

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 7.

## Концепт

> [!abstract] Mental model
> `repartition` — full shuffle, точное количество partition'ов, balanced. `coalesce` — без shuffle (объединяет соседние partition'ы), быстро, но может быть unbalanced. Перед записью обычно `coalesce(N)` чтобы не плодить мелкие файлы; `repartition` для re-balancing перед join.

### Сравнение

| Операция | Shuffle? | Может increase? | Может decrease? | Balanced? |
|---|---|---|---|---|
| `repartition(N)` | да (round-robin) | да | да | да |
| `repartition("col")` | да (hash) | да | да | да (по hash) |
| `repartition(N, "col")` | да (hash + N) | да | да | да |
| `coalesce(N)` | нет | **нет** | да | **нет**, может skew |
| `repartitionByRange("col")` | да (range partitioning) | да | да | да |

### Когда что

```python
# 1. Перед записью большого dataset — уменьшить число файлов
df.coalesce(8).write.parquet("output/")
# но если данные уже неравномерны — лучше repartition

# 2. Перед write partitioned by date — нужно repartition by date
(df.repartition("order_date")
   .write.partitionBy("order_date").parquet("output/"))
# иначе каждый input partition создаст файл в каждой output partition → small files explosion

# 3. После heavy filter — partition'ы маленькие → coalesce
filtered = df.filter(col("status") == "paid")
filtered.coalesce(16).write.parquet("output/")

# 4. Перед join больших → repartition для balanced parallelism
left.repartition(64, "user_id").join(right.repartition(64, "user_id"), "user_id")
```

### File sizing — практическое правило

| Слой | Целевой размер файла |
|---|---|
| Bronze (raw) | 128-512 MB |
| Silver (cleaned) | 256-512 MB |
| Gold (marts) | 128-256 MB (быстрее partition pruning) |

Слишком маленькие (< 64MB) — overhead на per-file open/close. Слишком большие (> 1-2 GB) — медленное reading отдельных rows и плохая parallelism.

### `coalesce` без shuffle — как это работает?

`coalesce(8)` берёт текущие partition'ы и объединяет соседние. Если у тебя 200 partition'ов разного размера — coalesce(8) даст 8 partition'ов сильно разного размера. **Без re-balancing**.

Если хочешь и уменьшение, и balanced → `repartition(8)`.

### `repartitionByRange`

```python
# для time-series + ORDER BY date queries → range partitions ускоряют read
df.repartitionByRange(20, "order_date").write.parquet("output/")
```

Каждый file охватывает диапазон дат → reader пропускает целые files если filter `WHERE date BETWEEN ...`.

## Шаги

1. Открой `templates/coalesce_baseline.py`.
2. Запуск без coalesce → видишь 200 файлов (default shuffle.partitions).
3. С `coalesce(8)` → 8 файлов.
4. С `repartition(8)` → 8 balanced файлов (но extra shuffle).
5. С `repartition("country")` → файлов столько, сколько unique country.
6. Проверь sizes: `du -sh output/*.parquet`.

## Interactive scenario

> [!warning] Ситуация
> Pipeline пишет в S3 1500 файлов размером ~5 MB каждый. Downstream Spark job читает медленно. Что делать?

> [!success]- Разбор
> Это **small files problem**. Решения:
> 1) Перед write: `df.coalesce(50)` или `repartition(50)` если unbalanced. Целевой размер ~128MB → 5MB×1500 = 7.5GB / 128MB ≈ 60 файлов. Округли до 50-64.
> 2) Long-term: компактить старые файлы через retro-compaction job (см. L07-07).
> 3) Если partitioned by date — `repartition("date")` чтобы каждая дата = 1 файл.

> [!warning] Ситуация 2
> Job был быстрый, добавили `coalesce(1)` для "одного аккуратного файла", теперь висит 1 час.

> [!success]- Разбор
> `coalesce(1)` → одна task пишет всё → нет параллелизма → весь dataset через одного executor → OOM или slow.
> Решения: 1) Если файл должен быть один — пиши N partition'ов, потом отдельный compaction. 2) `repartition(1)` хоть и shuffle'ит, но даст параллелизм upstream stages. 3) Часто 1 файл — false requirement; consumer всё равно читает parallel'но.

## AI prompts

> [!example] File sizing prompt
> "Мой Spark job пишет 200 файлов по ~3MB каждый в bronze layer. Total size 600MB. Downstream queries филтруют по `country`. Помоги мне выбрать: coalesce(N) vs repartition(N) vs repartition('country'). Целевой file size 128MB. Объясни trade-off каждого варианта."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
spark/jobs/coalesce_baseline.py
docs/notes/file-sizing.md
```

## Exit criteria

- [ ] Знаешь разницу `repartition` vs `coalesce` за 30 секунд.
- [ ] Целевой file size 128MB-1GB запомнен.
- [ ] Применил `repartition("col")` перед `partitionBy()` write.
- [ ] Понимаешь, почему `coalesce(1)` опасен.

## Spaced repetition

- D1: повторить таблицу когда что использовать.
- D7: проверить файлы в bronze/silver — какие размеры?
- D30: review pipeline output — small files есть?
