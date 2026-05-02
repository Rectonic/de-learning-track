# Quiz — L07-06 Partition pruning

> Confidence до: __ / 5

> [!question] 1. Что такое partition pruning?
> [!success]- Ответ
> Filter применяется к директориям ДО открытия файлов. WHERE date='X' → reader открывает только partition directory date=X. Файлы в других дат не trying открыть. I/O экономия в десятки раз.

> [!question] 2. Какие filter'ы поддерживают pruning?
> [!success]- Ответ
> Equality (`=`), `IN`, `BETWEEN`, `>=`/`<=`/`>`/`<`. Главное: filter использует partition column **напрямую**, без cast или function.

> [!question] 3. `WHERE year(order_date) = 2026` — pruning работает?
> [!success]- Ответ
> НЕТ. Function на partition column ломает pruning. Reader не может сравнивать `year(...)` с partition values без открытия файлов. Перепиши: `order_date >= '2026-01-01' AND order_date < '2027-01-01'`.

> [!question] 4. Как подтвердить, что pruning сработал?
> [!success]- Ответ
> `df.explain(True)` → ищи строку `PartitionFilters: [...]` в FileScan. Если пустой `[]` — не работает. Spark UI Stage Detail → Number of files read должно быть << total.

> [!question] 5. Type inference ломает pruning — пример?
> [!success]- Ответ
> partition `date_str=2026-04-15`. Spark inferred это как date type. Filter сравнивает со string → mismatch → нет pruning. Fix: явная schema или отключи `partitionColumnTypeInference.enabled`.

> [!question] 6. Multi-level partition — преимущество?
> [!success]- Ответ
> `region/date` → filter по обоим открывает один directory. Высокий pruning power. Но: anti-pattern — high-cardinality keys (order_id), миллионы directories → metastore overload. Партиционируй средне-cardinality.

> Confidence после: __ / 5
