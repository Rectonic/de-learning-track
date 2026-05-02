---
lesson_code: L07-06
phase: 7
order: 6
title: Partition pruning lab
duration_hours: 2
prerequisites: [L04-04, L07-01]
project: P7
artifacts: [partitioned-read.py]
tags: [spark, partition-pruning, parquet, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Самая большая perf-победа в lakehouse-запросах — **не читать ненужные файлы вообще**. Partition pruning превращает "scan 1TB" в "scan 5GB" если правильно партиционировано и filter использует partition column. Без понимания pruning у тебя не быстрый Spark, у тебя дорогой Spark.

## Outcomes

После урока ты можешь:
1. Подтвердить partition pruning через `explain()` (строка `PartitionFilters: [...]`).
2. Узнать, какие типы filter'ов поддерживают pruning (equality, range, IN-list).
3. Избежать anti-pattern'ов: cast в filter, function на partition column.
4. Использовать `spark.sql.sources.partitionColumnTypeInference.enabled` правильно.
5. Сочетать partition pruning + predicate pushdown + column pruning для тройной выгоды.

## Prerequisites

- [[L04-04-partitioning-by-date|L04-04]] — Hive-style partitions.
- [[L07-02-spark-explain-plans|L07-02]] — explain plans.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 7.

## Концепт

> [!abstract] Mental model
> Partition pruning = filter применяется к **директориям до open'а файлов**. `WHERE order_date='2026-04-15'` → reader открывает только `order_date=2026-04-15/` directory. Files в других дат даже не trying открыть.

### Что включает pruning

```python
# Dataset partitioned by order_date

# ✅ pruning работает
df.filter(col("order_date") == "2026-04-15")
df.filter(col("order_date").between("2026-04-01", "2026-04-30"))
df.filter(col("order_date").isin("2026-04-15", "2026-04-20"))
df.filter(col("order_date") >= "2026-04-15")

# ❌ pruning ломается
df.filter(year(col("order_date")) == 2026)              # function на col
df.filter(col("order_date").cast("date") == "2026-04-15")  # cast
df.filter(col("order_date") == lit("2026-04-15").cast("date"))  # mismatch type

# ❌ pruning не помогает (filter не на partition col)
df.filter(col("status") == "paid")    # status — не partition col → pruning отдельно

# ✅ комбинация — лучший случай
df.filter((col("order_date") == "2026-04-15") & (col("status") == "paid"))
# partition pruning по date + predicate pushdown по status
```

### Как проверить, работает ли pruning

```python
df.explain(True)
# Look for:
# +- *(1) FileScan parquet ...
#       PartitionFilters: [isnotnull(order_date#X), (order_date#X = 2026-04-15)],
#       PushedFilters: [...]
```

`PartitionFilters: []` пустой → **pruning не работает**, читаешь всё.

### Sanity-check через physical plan

```python
df.queryExecution.executedPlan.collectLeaves()
# Покажет, какие partition'ы реально откроются
```

Альтернатива: посмотри в Spark UI → Stage Detail → "Number of files read" / "Bytes read". Если читаешь весь dataset вместо одной партиции — pruning не сработал.

### Type inference gotcha

По умолчанию Spark читает partition column как inferred type (string → если все цифры, может infer'ить как int). Если ожидаешь string filter, а Spark inferred int — pruning сломается из-за type mismatch.

```python
# safe approach
spark.read.option("basePath", "...") \
    .schema(my_schema) \
    .parquet(...)
# Or:
spark.conf.set("spark.sql.sources.partitionColumnTypeInference.enabled", "false")
```

### Multi-level partitions

```
bronze/orders/
  region=US/order_date=2026-04-15/
  region=US/order_date=2026-04-16/
  region=DE/order_date=2026-04-15/
```

Filter `WHERE region='US' AND order_date='2026-04-15'` → откроет один directory. Высокий уровень pruning power.

Но: anti-pattern из L04-05 — high-cardinality partition key (`order_id`) → миллионы directories → metastore лежит. Партиционируй по 1-2 средне-cardinality колонкам.

## Шаги

1. Используй `templates/partitioned_read.py` — генерирует partitioned dataset (30 дней × 3 региона), затем 4 запроса.
2. Запуск, читай `explain(True)` для каждого.
3. Проверь Spark UI → Number of files read.
4. Сломай pruning: добавь `cast` или `function` → видишь `PartitionFilters: []`.

## Interactive scenario

> [!warning] Ситуация
> Запрос `SELECT * FROM orders WHERE date_str = '2026-04-15'`. Партиционирование по `date_str`. Время: 60 sec. `explain()` показывает `PartitionFilters: []`. Что не так?

> [!success]- Разбор
> Type inference: Spark inferred `date_str` как `date` (auto), а в filter ты сравниваешь со string '2026-04-15'. Mismatch → no pruning. Решения:
> 1) Явная schema при чтении.
> 2) Отключи type inference: `spark.conf.set("spark.sql.sources.partitionColumnTypeInference.enabled", "false")`.
> 3) Сравни тот же тип: `col("date_str") == lit("2026-04-15").cast("string")`.

> [!warning] Ситуация 2
> Партиционирование по `event_hour`, 24×N partition'ов. Filter `WHERE hour BETWEEN 10 AND 14` — pruning работает, но всё равно медленно.

> [!success]- Разбор
> Pruning работает (5 hours из 24 = 80% skip), но в каждой партиции — много данных или слишком мелких файлов. Доп. оптимизации:
> 1) Внутри партиций добавь sortBy для **predicate pushdown эффективности** (range queries).
> 2) Bucketing по `user_id` чтобы JOIN с user dim был cheap (см. Spark bucketing).
> 3) Если данные ходят по time-series — `Z-ORDER` (Delta/Iceberg fix) для multi-column locality.

## AI prompts

> [!example] Pruning audit prompt
> "Вот мой query и explain output: `[paste]`. Партиционирование по `order_date`. Помоги проверить: 1) работает ли partition pruning. 2) если нет — почему (type mismatch, function, cast). 3) что в filter сделать, чтобы заработало. 4) дополнительные оптимизации (column pruning, predicate pushdown)."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
spark/jobs/partitioned_read.py
```

## Exit criteria

- [ ] Можешь подтвердить pruning через `explain()`.
- [ ] Знаешь причины breakage (cast, function, type mismatch).
- [ ] Понимаешь связку pruning + pushdown + column pruning.

## Spaced repetition

- D1: повторить anti-patterns.
- D7: проверить production query — pruning работает?
- D30: review всех своих queries по партиционированному dataset.
