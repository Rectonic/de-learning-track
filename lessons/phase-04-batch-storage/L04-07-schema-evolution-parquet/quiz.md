# Quiz — L04-07 Schema evolution Parquet

> Confidence до: __ / 5

> [!question] 1. Parquet schema — где хранится?
> [!success]- Ответ
> Embedded в файл (footer). Каждый Parquet self-describing. Reader не нуждается в external schema registry.

> [!question] 2. Какие schema changes safe?
> [!success]- Ответ
> Add optional col (null padding для старых), widen type (int32 → int64, float32 → float64), rename только через alias map. Drop col safe для downstream который его не selects.

> [!success]- Ответ
> ABI breaking: type change (string → int), required → required-and-different, drop col используемого downstream.

> [!question] 3. pyarrow по умолчанию при schema mismatch?
> [!success]- Ответ
> Falls back на per-file schema или fails при `to_table()`. Нужно explicit `unify_schemas=True` через `pyarrow.dataset` или manual cast.

> [!question] 4. Spark mergeSchema option?
> [!success]- Ответ
> `spark.read.option("mergeSchema", "true").parquet(...)`. Spark unifies cols across files: missing → null, type widen automatic.

> [!question] 5. Vendor добавил tax_amount — что делаешь?
> [!success]- Ответ
> Bronze: unify_schemas=True → null для старых файлов. Silver/staging: `coalesce(tax_amount, 0)` или явный default. Bump schema_version в manifest.

> [!question] 6. Iceberg vs raw Parquet schema evolution?
> [!success]- Ответ
> Iceberg: first-class. `ALTER TABLE ADD COLUMN`, drop, rename через unique field IDs (не зависят от позиции). Raw Parquet: только additive + widening.

> Confidence после: __ / 5
