---
lesson_code: L07-10
phase: 7
order: 10
title: Spark vs DuckDB — когда что
duration_hours: 1.5
prerequisites: [L07-01]
project: P7
artifacts: [benchmarks/spark-vs-duckdb.md]
tags: [spark, duckdb, benchmarks, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> "Spark всегда" — это карго-культ. На датасетах < 100GB DuckDB часто быстрее в десятки раз: нет JVM startup, нет shuffle, single-process columnar engine. Но Spark выигрывает на distributed workloads, на таблицах с многими readers/writers, на streaming. Без понимания границы переплачиваешь компьютом и временем.

## Outcomes

После урока ты можешь:
1. На основе размера данных и типа workload выбрать Spark vs DuckDB.
2. Запустить один и тот же запрос в обоих движках и сравнить wall time + RAM.
3. Назвать четыре сценария где DuckDB — лучший выбор.
4. Назвать четыре сценария где Spark остаётся незаменим.

## Prerequisites

- [[L07-01-pyspark-dataframe-baseline|L07-01]] — Spark baseline.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 7.

## Концепт

> [!abstract] Mental model
> **Spark** — distributed compute поверх кластера. Платишь shuffle/network/JVM overhead, получаешь scale до петабайт.
> **DuckDB** — single-process columnar engine, in-process в Python. Без сети, без shuffle, vectorized execution. Меньше overhead, ограничен одной машиной (но "одна машина" в 2026 = до 256GB RAM, многие TB локально).

### Где DuckDB выигрывает

1. **Local analytics на Parquet/CSV** до ~100GB.
2. **dbt-duckdb** в CI: тестовый прогон моделей с минимальной инфраструктурой.
3. **Notebook EDA**: импорт `import duckdb`, запрос Parquet как SQL без копирования.
4. **Athena-локально**: read из S3/MinIO + partition pruning + predicate pushdown.

### Где Spark выигрывает

1. **Distributed compute > 1 машина**: датасет не помещается в RAM крупнейшего box'а.
2. **Streaming**: Structured Streaming или Spark Connect.
3. **Многопоточные writers с MERGE/upsert**: Iceberg/Delta поверх Spark.
4. **Cluster-side ML**: Spark MLlib, GraphX, embedding'и.

### Решающее правило

```
data_size < 100GB AND single-machine OK AND read-heavy?
    → DuckDB
data_size > 1TB OR streaming OR concurrent writers?
    → Spark
in-between?
    → benchmark обоих
```

### Honest бенчмарк

```python
import time
import duckdb
from pyspark.sql import SparkSession

t0 = time.perf_counter()
duckdb.sql("""
  SELECT country, SUM(amount)
  FROM 'data/orders/*.parquet'
  WHERE order_date >= '2026-04-01'
  GROUP BY country
""").show()
print("duckdb:", time.perf_counter() - t0)

spark = SparkSession.builder.master("local[*]").getOrCreate()
t0 = time.perf_counter()
(spark.read.parquet("data/orders")
    .filter("order_date >= '2026-04-01'")
    .groupBy("country").sum("amount")
    .collect())
print("spark:", time.perf_counter() - t0)
```

На 5GB Parquet типичный результат: DuckDB ~3 сек, Spark ~12 сек (включая JVM startup + shuffle). На 5TB наоборот — DuckDB OOM, Spark линейно scale'ит.

## Шаги

1. Запусти `templates/bench.py` — генерирует 100MB / 1GB / 10GB Parquet (или меньше для laptop).
2. Замеряет wall time + RAM peak для одинакового aggregate в обоих движках.
3. Запиши результаты в `benchmarks/spark-vs-duckdb.md`.

## Interactive scenario

> [!warning] Ситуация
> Аналитики попросили daily report по 50GB Parquet (год данных, 50 columns). Pipeline сейчас на Spark, занимает 15 минут на single-node EMR. Что предложить?

> [!success]- Разбор
> Migrate на DuckDB. Аргументы:
> 1) 50GB columnar Parquet → ~10GB фактически читается с predicate/column pruning.
> 2) DuckDB single-process, без shuffle overhead.
> 3) Можно запустить на t3.2xlarge (32GB RAM) вместо EMR cluster — экономия 5–10× на cost.
> 4) Скорость скорее всего вырастет в 3–5×.
> Минус: нет distributed fault-tolerance, но для 15-минутного daily job overkill.

## AI prompts

> [!example] Engine choice prompt
> "Job description: `[size, frequency, output, concurrency]`. Текущий stack: `[Spark/EMR/...]`. Помоги решить — Spark или DuckDB. Покажи decision tree (size ≷ 100GB, single-machine ≷ да, streaming ≷ да). Бенчмарк-prompt и метрики для записи."

## Quiz

См. [[quiz]] — 5 вопросов.

## Anki

См. [[anki|anki.csv]] — 5 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
benchmarks/spark-vs-duckdb.md
spark/jobs/bench.py
```

## Exit criteria

- [ ] Запустил benchmark на одинаковом запросе в обоих движках.
- [ ] Знаешь four-and-four list (DuckDB scenarios / Spark scenarios).
- [ ] Можешь объяснить, почему Spark медленнее на small data (JVM + shuffle overhead).

## Spaced repetition

- D1: повторить решающее правило.
- D7: проверить production job — не пора ли мигрировать на DuckDB.
- D30: финальный обзор Phase 07: Spark/Iceberg/Delta/DuckDB — какие из них для Retail 360.
