---
lesson_code: L07-02
phase: 7
order: 2
title: Spark explain plans
duration_hours: 1.5
prerequisites: [L07-01]
project: P7
artifacts: [explain-spark.md]
tags: [spark, explain, optimizer, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Spark perf — это не "добавить больше памяти". Большинство выигрышей приходят из **физического плана** — predicate pushdown, broadcast vs shuffle, partition pruning, project pruning. Без чтения `explain()` ты лечишь симптомы (executor OOM, slow stage), не причину.

## Outcomes

После урока ты можешь:
1. Прочитать `df.explain()` и найти `Scan`, `Filter`, `Project`, `Exchange`, `*Join`, `Aggregate`.
2. Различать `BroadcastHashJoin` vs `SortMergeJoin` vs `BroadcastNestedLoopJoin`.
3. Видеть в плане `PushedFilters`, `PartitionFilters`, `DataFilters` и понимать, что из них pushdown.
4. Понимать, что `*` перед оператором означает `WholeStageCodegen` (хорошо).
5. Использовать `explain("formatted")` для длинных планов.

## Prerequisites

- [[L07-01-pyspark-dataframe-baseline|L07-01]] — DataFrame базовое.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 7.

## Концепт

> [!abstract] Mental model
> `explain()` показывает, **что Spark на самом деле сделает**, а не что ты написал. Catalyst мог переставить, удалить, заменить операции. Чтение плана = диалог с оптимизатором: "ты понял меня правильно?"

### Структура плана (сверху вниз)

```
== Physical Plan ==
*(2) HashAggregate(keys=[country#1], functions=[sum(amount_usd#2)])
+- Exchange hashpartitioning(country#1, 8)
   +- *(1) HashAggregate(keys=[country#1], functions=[partial_sum(amount_usd#2)])
      +- *(1) Project [country#1, amount_usd#2]
         +- *(1) Filter (isnotnull(status#3) AND (status#3 = paid))
            +- *(1) FileScan parquet [country#1,amount_usd#2,status#3]
                  Batched: true, DataFilters: [isnotnull(status#3), (status#3 = paid)],
                  Format: Parquet, Location: ..., PartitionFilters: [],
                  PushedFilters: [IsNotNull(status), EqualTo(status,paid)]
```

Читать снизу вверх (порядок выполнения):

1. **FileScan parquet** — читаем файлы. `PushedFilters` — Spark спустил filter в Parquet reader. `PartitionFilters` — фильтрация на partition path level. `DataFilters` — re-applied на DataFrame side для safety.
2. **Filter** — повторная проверка после scan (на случай, если pushdown был partial).
3. **Project** — выбираем только нужные колонки (column pruning).
4. **HashAggregate (partial)** — частичная агрегация в каждом partition.
5. **Exchange** — shuffle: данные перераспределяются по `country` hash.
6. **HashAggregate (final)** — финальная агрегация после shuffle.

`*(N)` = WholeStageCodegen group N — компилируется в один Java method для скорости. **Хорошо**, когда видишь звёздочки.

### Join plans

| Plan | Когда |
|---|---|
| `BroadcastHashJoin` | Маленькая таблица (<10MB по умолчанию, см. `spark.sql.autoBroadcastJoinThreshold`) бродкастится на все executors. Быстро. |
| `SortMergeJoin` | Обе большие — sort + merge. Дороже, но универсально. |
| `ShuffleHashJoin` | Между двумя — реже, нужен явный hint. |
| `BroadcastNestedLoopJoin` | **Тревожный знак**: cross join или non-equi join. O(N*M). Обычно баг. |

### Pushdown — ключевая оптимизация

**Predicate pushdown** = filter спускается в reader. Parquet reader пропускает row-groups, которые не подходят (по min/max statistics). Эффект: читаем 10% файла вместо 100%.

**Partition pushdown** = filter по partition column (`order_date='2026-04-28'`). Reader даже не открывает другие directory. Эффект: читаем 1 day вместо всего dataset.

**Project pushdown** (column pruning) = читаем только нужные колонки. Parquet — column-oriented, это бесплатно.

### `explain` режимы

```python
df.explain()                # default — physical plan
df.explain(True)            # parsed → analyzed → optimized → physical (full)
df.explain("formatted")     # human-readable, одна операция per line с деталями
df.explain("cost")          # cost-based optimizer estimates
```

Для длинных планов начинай с `"formatted"`.

## Шаги

1. Открой `templates/explain_lab.py` — серия запросов с `explain()`.
2. Запусти, читай вывод сверху вниз.
3. Найди `PushedFilters: []` — это место без pushdown'а.
4. Поправь запрос так, чтобы pushdown появился (см. интерактив-сценарий).
5. Запиши свои находки в `templates/explain-spark.md`.

## Interactive scenario

> [!warning] Ситуация
> Запрос `df.filter("date_str >= '2026-04-01'").count()` на parquet, партиционированном по `date_str`. Ожидание: pushdown на partition. В `explain()` видишь `PartitionFilters: []`.

> [!success]- Разбор
> Если `date_str` — string, нужно cast or matching format. Часто причина: партиция называется `date_str=2026-04-01` (string), а filter сравнивает с datetime literal. Convert тип. Альтернатива: filter в SQL `WHERE date_str >= '2026-04-01'` с тем же типом. Проверь через `df.queryExecution.optimizedPlan` — Spark часто молча убирает pushdown если типы расходятся.

> [!warning] Ситуация 2
> Join маленькой таблицы (1MB) с большой даёт `SortMergeJoin`, а не Broadcast. Почему?

> [!success]- Разбор
> Spark не знает размер до runtime, если таблица читается из source без statistics. Решения: 1) `spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "20MB")` — но это не помогает, если он не оценивает. 2) Hint: `large.join(broadcast(small), "key")`. 3) `ANALYZE TABLE small COMPUTE STATISTICS` — чтобы Spark знал. AQE (Adaptive Query Execution) часто решает эту проблему автоматически в runtime.

## AI prompts

> [!example] Plan analysis
> "Вот мой `explain()`: `[paste]`. Объясни мне shaped: какие операции выполняются в каком порядке, где shuffles, где pushdown работает, а где нет. Назови ровно три improvement'а в порядке impact'а: что сделать первым."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 7 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
spark/
  explain-spark.md          # сравнения before/after для типовых запросов
  jobs/explain_lab.py
```

## Exit criteria

- [ ] Можешь читать `explain()` сверху вниз и снизу вверх.
- [ ] Находишь `Exchange` (shuffle) и понимаешь, дорого ли.
- [ ] Знаешь Broadcast vs SortMerge join trade-off.
- [ ] Можешь увидеть отсутствие pushdown'а и догадаться почему.

## Spaced repetition

- D1: повторить таблицу join plans.
- D7: проанализировать explain трёх своих запросов.
- D30: review production query — pushdown работает?
