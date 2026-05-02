# Quiz — L07-02 Explain plans

> Confidence до: __ / 5

> [!question] 1. Что значит `*(2)` перед оператором в плане?
> [!success]- Ответ
> WholeStageCodegen group 2 — Spark скомпилировал группу операций в один Java method. Хороший знак (быстрая compiled execution). Группы разделены boundaries (Exchange).

> [!question] 2. Predicate pushdown vs partition pushdown vs column pruning?
> [!success]- Ответ
> Predicate: filter спускается в Parquet reader (по min/max row-group statistics). Partition: filter по partition column пропускает целые directory. Column pruning: читаем только нужные колонки. Все три снижают I/O.

> [!question] 3. BroadcastHashJoin когда работает?
> [!success]- Ответ
> Когда одна таблица < `spark.sql.autoBroadcastJoinThreshold` (default 10MB) или есть hint `broadcast(df)`. Маленькая таблица копируется на все executors → JOIN без shuffle. Очень быстро.

> [!question] 4. SortMergeJoin vs ShuffleHashJoin?
> [!success]- Ответ
> Обе включают shuffle. SortMerge (default для больших): shuffle + sort + merge. ShuffleHash: shuffle + hash table — реже, нужен hint, требует, чтобы partition'ы влезали в memory.

> [!question] 5. `BroadcastNestedLoopJoin` — что это и почему тревога?
> [!success]- Ответ
> Cross join или non-equi join (`<=`, `BETWEEN`). O(N*M) cost. Обычно баг — забыли equality condition или используют диапазонный JOIN. Проверить, не должно ли быть equi-join.

> [!question] 6. `PushedFilters: []` в FileScan parquet — что не так?
> [!success]- Ответ
> Filter не спустился. Причины: 1) типы не совпадают (date vs string). 2) Funcition в filter не поддерживается reader'ом. 3) Filter использует UDF. Решение: cast явно, упростить filter, проверить optimizedPlan для деталей.

> Confidence после: __ / 5
