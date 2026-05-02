# Quiz — L04-04 Partitioning by date

> Confidence до: __ / 5

> [!question] 1. Что такое Hive-style partitioning?
> [!success]- Ответ
> Partition column → directory name `key=value` (например `order_date=2026-04-28/`). Engine читает path → знает значение column без чтения файлов → filter pushdown.

> [!question] 2. Когда partition by column?
> [!success]- Ответ
> Если column часто в `WHERE`-clause AND cardinality умеренная (30–3650). Date по дням для 1–10 лет — sweet spot.

> [!question] 3. Partition pruning что делает?
> [!success]- Ответ
> Engine matches filter (`WHERE order_date = X`) к directory names → читает только matching directories. ×100–1000 IO reduction.

> [!question] 4. Почему partition by customer_id плохо?
> [!success]- Ответ
> High cardinality (100k+) → 100k directories с маленькими файлами. Many small files = slow IO + metadata overhead. Lookup by customer лучше через sort within partition.

> [!question] 5. pyarrow `write_to_dataset` — ключевые args?
> [!success]- Ответ
> `root_path`, `partition_cols=["order_date"]`, `existing_data_behavior` (delete_matching / overwrite_or_ignore). Pyarrow создаёт Hive-style structure.

> [!question] 6. Over-partition example?
> [!success]- Ответ
> `order_date/hour/minute` для batch → каждая папка single file 1KB. Penalty: filesystem metadata, slow listings. Только если query всегда down to minute.

> Confidence после: __ / 5
