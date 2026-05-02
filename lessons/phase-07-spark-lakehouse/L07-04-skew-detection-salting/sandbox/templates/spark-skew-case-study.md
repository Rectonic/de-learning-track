# Spark skew case study — fact × country

## Симптомы

- Stage stuck at 15/16. Max task: 45 sec, median: 3 sec (15× skew).
- Один executor at 95% CPU.

## Hot key analysis

```
country  count
-------  -------
US       9,000,000   ← 90% 
DE       111,111
FR       111,111
...
```

US — hot key (10× over next).

## Решения tried

| # | Решение | Результат |
|---|---|---|
| 1 | AQE skew handling default settings | partial improvement: 35s max |
| 2 | AQE с `skewedPartitionFactor=3` + `threshold=64MB` | max 12s, существенный win |
| 3 | Broadcast country dim (10 rows) | оптимально — нет shuffle вообще |

## Решение принято

Broadcast dim для этого случая (dim тривиально мал). Salting не требуется.

## Когда salting понадобился бы

- Если бы dim была 500MB (broadcast невозможен) и AQE не справлялся.
- Salting:
  ```python
  N = 16
  fact_salted = fact.withColumn("salt_key",
      F.concat(F.col("country"), F.lit("_"), (F.rand() * N).cast("int")))
  dim_replicated = (dim
      .withColumn("salt", F.explode(F.array(*[F.lit(i) for i in range(N)])))
      .withColumn("salt_key", F.concat(F.col("code"), F.lit("_"), F.col("salt"))))
  joined = fact_salted.join(dim_replicated, "salt_key")
  ```

## Lessons learned

1. Skew = первая гипотеза для long-tail stages.
2. `groupBy(key).count()` на любом подозрительном join'е → выявляет hot keys.
3. AQE решает 80% случаев бесплатно.
4. Salting — escape hatch, не первый инструмент.
