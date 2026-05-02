# Quiz — L07-03 Joins

> Confidence до: __ / 5

> [!question] 1. BroadcastHashJoin когда default?
> [!success]- Ответ
> Когда одна таблица < `spark.sql.autoBroadcastJoinThreshold` (default 10MB) или `broadcast(df)` hint. Маленькая копируется на все executors → JOIN без shuffle. Очень быстро.

> [!question] 2. SortMergeJoin что делает?
> [!success]- Ответ
> Shuffle обеих таблиц по hash от ключа → sort внутри partition → merge. Дорого, но универсально для большой × большой. Default для больших.

> [!question] 3. AQE в Spark 3.2+ — что включено?
> [!success]- Ответ
> Adaptive Query Execution включен по умолчанию. Делает: convert SMJ→BHJ при runtime size < threshold, coalesce small partitions после shuffle, skew join handling (split skewed partitions).

> [!question] 4. `broadcast(small)` hint vs `autoBroadcastJoinThreshold`?
> [!success]- Ответ
> Hint лучше: per-query, явно для конкретного join'а. Threshold глобальный → может неожиданно affectить другие queries. В коде используй hint.

> [!question] 5. Force broadcast 2GB → executor OOM. Почему?
> [!success]- Ответ
> Broadcasted таблица копируется в memory КАЖДОГО executor'а. Если executor memory = 4GB и broadcast = 2GB — мало места для остального. Решения: фильтр перед join, увеличить executor memory, или SMJ/SHJ.

> [!question] 6. BroadcastNestedLoopJoin в плане — что делать?
> [!success]- Ответ
> Тревога: cross join или non-equi (`>=`, `BETWEEN`, `LIKE` без equality). O(N*M). Проверить, должен ли быть equi-join (`ON a.id = b.id`). Часто это баг в условии JOIN'а.

> Confidence после: __ / 5
