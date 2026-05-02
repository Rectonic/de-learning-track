---
lesson_code: L07-04
phase: 7
order: 4
title: Skew — detection и salting
duration_hours: 2
prerequisites: [L07-03]
project: P7
artifacts: [spark-skew-case-study.md]
tags: [spark, skew, salting, performance, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Stage висит на 99% часами — это **skew**. Один partition содержит непропорционально много данных, его task'у некому помочь, кластер простаивает. Это самая частая perf-проблема в production. Лечится salt'ом, AQE skew-handling, или партиционированием.

## Outcomes

После урока ты можешь:
1. Обнаружить skew в Spark UI: stage stuck at 99%, max task time >> median.
2. Понять причину: highly-skewed key (NULL, 'unknown', главный customer).
3. Применить salting: разделить hot key на N синтетических подключей.
4. Использовать AQE skew-join handling — встроенное решение в Spark 3.x.
5. Решить, когда skew решается **на уровне данных** (фильтрация NULL, отдельный path для hot key), а не shuffling-tricks.

## Prerequisites

- [[L07-03-joins-shuffle-broadcast-sortmerge|L07-03]] — joins.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 7.

## Концепт

> [!abstract] Mental model
> Shuffle распределяет данные по hash(key). Если одно значение ключа имеет 80% rows — все они едут в один partition → один task делает 80% работы → stage висит. Skew = неравномерное распределение → нет параллелизма.

### Симптомы skew

В Spark UI → Stages → одной long stage:

- Median task duration: 5s. **Max task duration: 15min**. Один task в 180× медленнее.
- Median shuffle read: 50MB. **Max shuffle read: 5GB.**
- Один executor "горит" CPU/memory, остальные idle.
- Stage progress 199/200 → один task висит → eventually OOM или timeout.

### Типичные причины

| Причина | Пример |
|---|---|
| NULL keys | `JOIN ON a.user_id = b.user_id` где user_id NULL для 30% rows |
| 'unknown'/'default' values | `country='UNK'` для всех неизвестных |
| Power-law distribution | Top 1% customers генерируют 80% events |
| Wrong partition key | Партиционирование по `status='paid'` (95% от total) |

### Решения — в порядке предпочтения

#### 1. AQE skew-join handling (Spark 3.0+)

```python
spark.conf.set("spark.sql.adaptive.enabled", "true")
spark.conf.set("spark.sql.adaptive.skewJoin.enabled", "true")
spark.conf.set("spark.sql.adaptive.skewJoin.skewedPartitionFactor", "5")
spark.conf.set("spark.sql.adaptive.skewJoin.skewedPartitionThresholdInBytes", "256MB")
```

AQE detect'ит skew в runtime → split skewed partition на N → other side replicate'ится для соответствия. **Это первая попытка**.

#### 2. Filter NULL/garbage перед join

```python
# плохо
fact.join(dim, "user_id", "left")

# лучше
fact_clean = fact.filter(F.col("user_id").isNotNull())
fact_null = fact.filter(F.col("user_id").isNull())
fact_clean.join(dim, "user_id", "left")
# fact_null обрабатывается отдельно
```

#### 3. Salting (manual, для extreme cases)

```python
SALT_BUCKETS = 16

# Расширяем skewed side
fact_salted = fact.withColumn(
    "user_id_salted",
    F.concat(F.col("user_id"), F.lit("_"), (F.rand() * SALT_BUCKETS).cast("int"))
)

# Replicate dim N раз
dim_replicated = (
    dim.withColumn("salt", F.explode(F.array(*[F.lit(i) for i in range(SALT_BUCKETS)])))
       .withColumn("user_id_salted", F.concat(F.col("user_id"), F.lit("_"), F.col("salt")))
)

joined = fact_salted.join(dim_replicated, "user_id_salted")
```

Salt разделяет hot key на N подключей → load balancing. Cost: dim_replicated в N раз больше.

#### 4. Separate hot path (best for power-law)

Top-K hot keys → broadcast small dim для них, остальное — обычный join. Два branch + union.

### AQE vs salting — что выбрать?

| Случай | Выбор |
|---|---|
| Spark 3.0+, лёгкий-средний skew | AQE — попробуй сначала |
| Extreme skew (10000:1) | Salting + AQE |
| NULL keys | Filter перед join |
| Hot-key power-law | Separate hot path + union |

## Шаги

1. Используй `templates/skew_demo.py` — синтетический skewed dataset (90% rows have country='US').
2. Запусти без AQE skew handling → видишь long-tail task.
3. Включи AQE skew-handling → запусти снова → AQE split partition.
4. Применишь salting вручную → ещё быстрее (или нет — зависит от данных).
5. Запиши findings в `templates/spark-skew-case-study.md`.

## Interactive scenario

> [!warning] Ситуация
> Stage висит 30 минут на 199/200. Spark UI: max task duration 28min, median 4s. Один executor at 95% CPU. Что делаешь?

> [!success]- Разбор
> Классический skew. Шаги:
> 1) **Identify hot key**: добавь до join: `df.groupBy("join_key").count().orderBy(F.desc("count")).show(10)`. Посмотри top-K. Если один key = 50%+ — нашли.
> 2) **AQE check**: `spark.conf.get("spark.sql.adaptive.skewJoin.enabled")` должно быть `true`. Если false → включи.
> 3) **Filter NULL** если hot key — NULL.
> 4) **Salting** если AQE не помог.
> 5) **Long-term**: данные дизбалансные потому что dim неполный? Может, нужен лучший data model?

> [!warning] Ситуация 2
> AQE включен, но skew всё равно. Что проверить?

> [!success]- Разбор
> 1) `skewedPartitionFactor` — default 5. Если max partition в 4× от median, AQE не считает skewed. Снизь до 2-3.
> 2) `skewedPartitionThresholdInBytes` — default 256MB. Если skewed partition меньше, AQE не split'ит. Снизь до 64MB.
> 3) AQE работает только при shuffle. Если у тебя BroadcastHashJoin — не помогает (нет shuffle).
> 4) Проверь, что AQE действительно сработал: Spark UI → SQL tab → сравни logical и physical plan.

## AI prompts

> [!example] Diagnosis prompt
> "У меня stage 199/200 done, 30 минут на последнем task'е. Spark UI screenshots: `[paste]`. Помоги мне: 1) подтвердить что это skew. 2) Найти hot key (какой код запустить). 3) Решение в порядке: AQE settings, filter, salting. Объясни логику выбора."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 7 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
spark/jobs/skew_demo.py
docs/case-studies/spark-skew-case-study.md
```

## Exit criteria

- [ ] Можешь распознать skew в UI за 30 секунд.
- [ ] Знаешь 4 решения и порядок их пробования.
- [ ] Применил salting один раз.
- [ ] AQE skew-handling включён в твоей конфигурации.

## Spaced repetition

- D1: повторить причины skew и решения.
- D7: посмотреть production stage durations — есть ли skewed?
- D30: разобрать один реальный skew case.
