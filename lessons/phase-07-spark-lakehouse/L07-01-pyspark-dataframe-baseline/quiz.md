# Quiz — L07-01 PySpark baseline

> Confidence до: __ / 5

> [!question] 1. Transformation vs Action — примеры и поведение?
> [!success]- Ответ
> Transformation lazy: select, filter, groupBy, join, withColumn — ничего не считается, копится план. Action eager: show, count, collect, write — запускают физический план на executors.

> [!question] 2. Driver vs Executor роли?
> [!success]- Ответ
> Driver: программа на твоей машине, описывает план, отдаёт задачи. Executor: рабочий на кластере, выполняет tasks над partition'ами. Driver — НЕ хранилище данных.

> [!question] 3. Что значит `spark.sql.shuffle.partitions=200` и когда менять?
> [!success]- Ответ
> Default количество partition'ов после shuffle. На local или малых данных — слишком много (overhead). Снижай до 8-32 для dev. На production: 100-1000 MB на partition.

> [!question] 4. `.collect()` на 1B rows. Что произойдёт?
> [!success]- Ответ
> Driver OOM. Collect тянет ВСЕ rows в driver memory. Альтернативы: show(N), take(N), write на disk, foreach на executors. Driver — управляющий, не storage.

> [!question] 5. Что делает Catalyst optimizer?
> [!success]- Ответ
> Перекомбинирует логический план перед выполнением: column pruning (только нужные колонки), predicate pushdown (filter в read), join reordering, constant folding. Результат — physical plan для executors.

> [!question] 6. DataFrame API vs spark.sql() — что выбирать?
> [!success]- Ответ
> Одно и то же под капотом. SQL для агрегаций и сложных JOIN'ов читаемее. DataFrame для column-wise transformations и programmatic генерации pipeline. Используй оба, не догматично.

> [!question] 7. Как посмотреть, что Spark на самом деле сделает?
> [!success]- Ответ
> `df.explain()` — physical plan + optimized logical plan. `df.explain(True)` — все стадии (parsed → analyzed → optimized → physical). Это первое, что открываешь при perf-проблемах.

> Confidence после: __ / 5
