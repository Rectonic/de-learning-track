---
lesson_code: L07-03
phase: 7
order: 3
title: Spark joins — shuffle, broadcast, sort-merge
duration_hours: 2
prerequisites: [L07-01]
project: P7
artifacts: [join-strategies.py]
tags: [spark, join, shuffle, broadcast, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> JOIN — самая дорогая операция в Spark, и где-то 60% perf-проблем сводятся к "не тот join plan". Понимание broadcast vs sort-merge + умение применить hint — то, что отделяет Spark-аналитика от Spark-инженера.

## Outcomes

После урока ты можешь:
1. Объяснить три основных join strategy в Spark и trade-off'ы.
2. Заставить Spark использовать BroadcastHashJoin через hint.
3. Использовать `spark.sql.autoBroadcastJoinThreshold` правильно.
4. Видеть в `explain()` тип join и понимать, почему он выбран.
5. Применять AQE (Adaptive Query Execution) для runtime-replanning.

## Prerequisites

- [[L07-01-pyspark-dataframe-baseline|L07-01]], [[L07-02-spark-explain-plans|L07-02]].

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 7.

## Концепт

> [!abstract] Mental model
> Когда соединяешь две таблицы, Spark должен **разместить связанные ключи на одних executors**. Способов три: 1) скопировать маленькую на все executors (broadcast), 2) shuffle обе по hash от ключа (sort-merge), 3) shuffle и hash join. Выбор — про размер и характеристики данных.

### Три стратегии

#### 1. BroadcastHashJoin (BHJ)

```
Маленькая таблица (countries, 2 rows, 100 bytes)
       ↓ broadcast
[Executor 1] [Executor 2] ... [Executor N]
   countries↓  countries↓     countries↓
   ↓
   orders partition 1 ⨝ countries
   orders partition 2 ⨝ countries
   ...
```

- Размер маленькой ≤ `spark.sql.autoBroadcastJoinThreshold` (default 10MB).
- Нет shuffle.
- Очень быстрый. Default для small × large.
- Force: `large.join(broadcast(small), "key")`.

#### 2. SortMergeJoin (SMJ)

```
Big A → shuffle by hash(key) → 200 partitions sorted by key
Big B → shuffle by hash(key) → 200 partitions sorted by key
            ↓ merge per partition
         joined output
```

- Default для large × large.
- Shuffle обоих → дорого.
- Sort внутри partition → требует памяти, но spill на disk возможен.
- Универсально.

#### 3. ShuffleHashJoin (SHJ)

- Shuffle оба + hash table одной стороны в memory.
- Быстрее SMJ если build side влезает в memory.
- Реже используется automatically. Hint: `large.join(other.hint("shuffle_hash"), "key")`.

### Когда какой

| Случай | Plan |
|---|---|
| dim (1MB) × fact (10GB) | BHJ — default или hint |
| fact (10GB) × fact (5GB) | SMJ |
| fact (10GB) × medium (500MB), build влезает в memory | SHJ или AQE convert SMJ→SHJ |
| Cross/non-equi | BroadcastNestedLoopJoin (тревога) |

### AQE — Adaptive Query Execution

Spark 3.0+: re-planning **в runtime** на основе реальных размеров после shuffle. Включается:

```python
spark.conf.set("spark.sql.adaptive.enabled", "true")
spark.conf.set("spark.sql.adaptive.skewJoin.enabled", "true")
spark.conf.set("spark.sql.adaptive.coalescePartitions.enabled", "true")
```

Что AQE делает:
- **Convert SMJ → BHJ** если runtime-размер оказался меньше threshold'а.
- **Coalesce partitions** после shuffle, если они стали мелкими.
- **Skew join handling** — split большую partition на N (см. L07-04).

В Spark 3.2+ AQE включен **по умолчанию**. Не выключай без причины.

### Force broadcast vs autoBroadcastJoinThreshold

```python
# Способ 1: глобальный threshold
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "20MB")

# Способ 2: hint per query (предпочтительно)
orders.join(broadcast(countries), "country_code")

# Способ 3: SQL hint
spark.sql("SELECT /*+ BROADCAST(c) */ * FROM orders o JOIN countries c ON ...")
```

Hint лучше, потому что не аффектит другие запросы.

## Шаги

1. Используй `templates/join_strategies.py` — три эксперимента: BHJ, SMJ, SMJ+AQE-convert.
2. Запуск, читай `explain()` для каждого.
3. Сравни время в Spark UI (Stage durations).
4. Manually отключи AQE → запусти SMJ × small снова → видишь, что AQE не сработал.

## Interactive scenario

> [!warning] Ситуация
> Production query: orders (10GB) join customers (200MB) — AQE включен. Default — SortMergeJoin. Total: 5 минут. Можно ускорить?

> [!success]- Разбор
> 200MB > 10MB threshold → broadcast не auto. Опции: 1) Раздуй threshold до 256MB и включи broadcast: `spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "256MB")`. 2) Hint `broadcast(customers)` per query — лучше, потому что explicit. 3) Если customers всё-таки великоват для broadcast (executor memory пресс) — SHJ может быть лучше: `customers.hint("shuffle_hash")`. 4) Не забудь, что 200MB бродкастится N executors раз → если 50 executors, это 10GB network total. Считай.

> [!warning] Ситуация 2
> `BroadcastHashJoin` форсишь, executor падает с `OutOfMemoryError: Java heap space`.

> [!success]- Разбор
> Маленькая на самом деле не такая маленькая. Broadcasted таблица копируется в memory **каждого** executor'а. Если executor memory = 4GB, а broadcast 2GB — упадёт. Решения: 1) Снизь broadcast (фильтр перед join). 2) Увеличь executor memory. 3) Откажись от broadcast, используй SMJ.

## AI prompts

> [!example] Tuning prompt
> "Вот мой Spark job: `[paste]`. Joins: orders (10GB) × customers (200MB) × countries (5KB). Какие joins должны быть Broadcast, какие SortMerge, какие настройки/hints написать. Дай готовый код с обоснованием каждого hint'а."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 7 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
spark/jobs/join_strategies.py
spark/conf/spark-defaults.conf  # AQE на, broadcast threshold tuned
```

## Exit criteria

- [ ] Знаешь три join plan и когда какой.
- [ ] Можешь форсить BHJ через `broadcast()` hint.
- [ ] AQE включен в твоей конфигурации.
- [ ] Понимаешь, почему 200MB broadcast — это 200MB × N executors.

## Spaced repetition

- D1: повторить join таблицу.
- D7: разобрать explain трёх своих join'ов в проекте.
- D30: проверить, AQE включён ли в production?
