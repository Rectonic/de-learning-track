---
lesson_code: L07-01
phase: 7
order: 1
title: PySpark DataFrame baseline
duration_hours: 2
prerequisites: [L02-07]
project: P7
artifacts: [jobs/aggregations.py, conf/spark-defaults.conf]
tags: [spark, pyspark, dataframe, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> До Spark ты обрабатывал данные в Python/pandas — но это упирается в RAM одной машины. Spark — distributed engine, который **горизонтально масштабируется** на десятки/сотни executors. PySpark DataFrame API даёт тебе тот же mental model (фильтр, groupBy, join), но под капотом — это **lazy evaluation + Catalyst optimizer + физический план**, а не immediate execution. Этот сдвиг — главное.

## Outcomes

После урока ты можешь:
1. Запустить локальный SparkSession на ноутбуке (или в Docker) и прочитать parquet.
2. Прогрузить DataFrame, отфильтровать, агрегировать, и записать обратно.
3. Различать transformations (lazy) vs actions (eager) — и понимать, **когда вычисление реально происходит**.
4. Использовать `spark.sql()` и DataFrame API взаимозаменяемо.
5. Понимать роли driver, executor, partition, task — без этого нельзя обсуждать perf.

## Prerequisites

- [[L02-07-csv-parquet-pyarrow|L02-07]] — Parquet IO базовое.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 7.
- `02_PROJECT_CATALOG.md` → P6 (lakehouse), P7 (spark batch).

## Концепт

> [!abstract] Mental model
> Spark = "большой DataFrame на нескольких машинах". Driver — программа на твоей машине, которая описывает план. Executors — рабочие на cluster'е, которые выполняют задачи. Partition — кусок данных, который executor может обработать. Task — единица работы над partition'ом.

### Архитектура (минимум для start'а)

```
[Driver process]
    SparkSession → physical plan → tasks
        ↓
[Cluster manager: YARN / K8s / standalone]
        ↓
[Executor 1] [Executor 2] ... [Executor N]
   ├─ task   ├─ task          ├─ task
   ├─ task   ├─ task          ├─ task
   └─ ...    └─ ...           └─ ...
```

- **Local mode** (`master="local[*]"`): driver и executors в одном процессе, для dev.
- **Standalone/YARN/K8s**: распределённо.
- В обучении мы используем local mode.

### Lazy evaluation

```python
df = spark.read.parquet("bronze/orders/")        # transformation
df2 = df.filter(col("status") == "paid")          # transformation
df3 = df2.groupBy("country").sum("amount_usd")    # transformation
# До этого момента ничего не считалось! Только plan накапливался.

df3.show()    # action — план запускается, executors начинают работу
```

**Transformations** (lazy): `select`, `filter`, `groupBy`, `join`, `withColumn`, `agg`.
**Actions** (eager): `show`, `count`, `collect`, `take`, `write`.

Catalyst optimizer перекомбинирует план перед выполнением (column pruning, predicate pushdown, join reordering).

### DataFrame API vs SQL

```python
# DataFrame API
(spark.read.parquet("bronze/orders/")
 .filter(col("status") == "paid")
 .groupBy("country")
 .agg(sum("amount_usd").alias("revenue"))
 .show())

# SQL (тот же план)
spark.sql("""
SELECT country, sum(amount_usd) AS revenue
FROM parquet.`bronze/orders/`
WHERE status = 'paid'
GROUP BY country
""").show()
```

Одно и то же. Используй то, что читаемее в контексте. Часто SQL для агрегаций, DataFrame для column-wise transformations.

### Partitions — основа perf

- Partition = кусок данных, обрабатывается одним task'ом.
- Default `spark.sql.shuffle.partitions=200` — 200 partition'ов после shuffle.
- Слишком много → overhead. Слишком мало → не используем cluster + skew.
- Эмпирическое правило: 100-1000 MB на partition (input/output).
- На local mode 200 partition'ов — overkill. Понизь до 8: `spark.conf.set("spark.sql.shuffle.partitions", "8")`.

### Driver vs executor — ловушка

```python
# плохо
data = df.collect()      # ВСЕ rows тянутся в driver memory
for row in data:         # обработка на driver — теряем cluster
    ...

# хорошо
df.foreach(process_row)  # обработка на executors распределённо
df.write.parquet(...)    # write — тоже на executors
```

**Никогда** не делай `.collect()` на больших DataFrame — driver OOM.

## Шаги

1. Используй `templates/aggregations.py` — простой baseline job.
2. Запуск:
   ```bash
   pip install pyspark
   python aggregations.py
   ```
3. На моих 100 rows синтетики — пара секунд.
4. Открой Spark UI на http://localhost:4040 (когда job бежит) → Jobs → Stages → Tasks.
5. Смотри: stages, partitions, shuffle reads/writes.

## Interactive scenario

> [!warning] Ситуация
> Ты на dev'е написал `df.filter(...).groupBy(...).count()`. Запускаешь — занимает 30 секунд для 1GB. Аналитик-коллега запускает аналогичный запрос — у него 3 секунды. Что не так?

> [!success]- Разбор
> Проверки: 1) `spark.conf.get("spark.sql.shuffle.partitions")` — у него 8 (оптимально для local), у тебя default 200 (overhead). 2) `df.explain()` — predicate pushdown работает? 3) Размер partition'ов — `df.rdd.getNumPartitions()`. 4) Если читаешь parquet — он партиционирован? Hive-style partitions ускоряют filter в десятки раз.

> [!warning] Ситуация 2
> `df.collect()` упал с `OutOfMemoryError: Java heap space`. Что делать?

> [!success]- Разбор
> `.collect()` тянет всё в driver memory. На больших данных — никогда. Альтернативы: 1) `df.show(20)` для quick peek. 2) `df.take(1000)` для sample. 3) `df.write.parquet(...)` чтобы записать на disk. 4) `df.foreach(udf)` чтобы обработать на executors. Driver memory — НЕ для данных.

## AI prompts

> [!example] Migration prompt
> "У меня есть pandas-код для агрегации orders: `[paste]`. Перепиши в PySpark DataFrame API. Покажи: какие операции стали lazy, где actions, что покажет `df.explain()` для оптимизации. Не используй SQL string — только DataFrame API чтобы научиться."

## Quiz

См. [[quiz]] — 7 вопросов.

## Anki

См. [[anki|anki.csv]] — 7 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
spark/
  jobs/aggregations.py
  conf/spark-defaults.conf
```

## Exit criteria

- [ ] SparkSession поднимается локально, читает parquet.
- [ ] Знаешь разницу transformation vs action.
- [ ] Понимаешь partition concept и default 200.
- [ ] Никогда не вызовешь `.collect()` на большом DF.
- [ ] Можешь объяснить driver vs executor роли.

## Spaced repetition

- D1: повторить таблицу transformations vs actions.
- D7: написать second job на сложнее данных.
- D30: review своего кода — есть ли `.collect()` где не надо?
