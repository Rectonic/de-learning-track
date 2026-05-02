# Quiz — L04-02 CSV vs Parquet vs ORC

> Confidence до: __ / 5

> [!question] 1. Row-based vs columnar — главное отличие?
> [!success]- Ответ
> Row-based: вся row хранится contiguous (CSV, JSON, Avro). Columnar (Parquet, ORC): каждая column физически вместе → можно читать только нужные cols (column pruning) + лучшая compression (homogeneous data).

> [!question] 2. Зачем Parquet stale у DE?
> [!success]- Ответ
> Schema embedded, splittable (можно parallel read), columnar (column pruning + compression), predicate pushdown (читаем только нужные row groups), interop (Spark/DuckDB/Athena/Polars).

> [!question] 3. Когда CSV всё ещё уместен?
> [!success]- Ответ
> Landing zone (что прислал внешний vendor), human-readable exports, ad-hoc data exchange. Никогда — для analytical queries в production.

> [!question] 4. Parquet predicate pushdown как работает?
> [!success]- Ответ
> Каждая row-group имеет statistics (min/max). Engine читает statistics → пропускает row-groups без matching rows. Эффективен только если данные сортированы/партицированы по filter column.

> [!question] 5. CSV size vs Parquet — типичный multiplier?
> [!success]- Ответ
> 5–10× больше для CSV (без compression). С gzip CSV ближе, но всё равно медленнее на queries — нужен full parse каждый раз.

> [!question] 6. ORC vs Parquet — главные отличия?
> [!success]- Ответ
> Оба columnar. ORC лучше интегрирован в Hive (lightweight indexes, predicate filter inside file). Parquet шире поддерживается в Python ecosystem (pyarrow). Для нового проекта — Parquet.

> Confidence после: __ / 5
