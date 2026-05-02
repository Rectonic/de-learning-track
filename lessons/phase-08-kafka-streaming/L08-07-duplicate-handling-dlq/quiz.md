# Quiz — L08-07 Dedup & DLQ

> Confidence до: __ / 6

> [!question] 1. Приоритет dedup-стратегий?
> [!success]- Ответ
> 1) Idempotent sink (Iceberg/Delta MERGE по PK или Postgres ON CONFLICT) — лучший. 2) `dropDuplicates(keys, watermark)` — если sink не идемпотентный. 3) Explicit external dedup — последний resort.

> [!question] 2. Watermark в dropDuplicates — почему обязателен?
> [!success]- Ответ
> Без watermark Spark хранит set всех seen IDs forever → OOM. С watermark — забывает IDs старше окна. Окно должно быть >= ожидаемого reorder/duplicate window producer'а.

> [!question] 3. DLQ pattern — что туда отправлять?
> [!success]- Ответ
> Bad records: parse failures, schema violations, business logic errors. Original message + error message + timestamp + processing job ID. Main pipeline продолжает работу.

> [!question] 4. Дубль vs replay vs reprocess?
> [!success]- Ответ
> Дубль = ev получен >1 раза (bug-like, idempotency). Replay = намеренное повторное чтение (new consumer, backfill). Reprocess = пересчёт pipeline (bug fix, schema change).

> [!question] 5. Idempotent producer — заменяет dedup?
> [!success]- Ответ
> Только в пределах одной producer session + partition. После producer crash + restart — duplicates возможны. И не помогает против replay/reprocess. Sink-side idempotency всё равно нужен.

> [!question] 6. Postgres sink + дубли — оптимальное решение?
> [!success]- Ответ
> `INSERT ... ON CONFLICT (order_id) DO UPDATE/NOTHING`. Stateless для Spark, никакого state в memory, без watermark issues. Лучший pattern для idempotent JDBC sinks.

> Confidence после: __ / 6
