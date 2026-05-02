# Quiz — L08-05 Structured Streaming basics

> Confidence до: __ / 6

> [!question] 1. Что такое Structured Streaming mental model?
> [!success]- Ответ
> Unbounded DataFrame, который растёт каждый trigger interval. Spark micro-batches → applies same DataFrame plan как в batch. Sink: Kafka/Parquet/Delta/console. Output append/update/complete.

> [!question] 2. Output modes — когда какой?
> [!success]- Ответ
> append = без aggregation или с watermark (INSERT). update = aggregations (upsert в JDBC). complete = aggregations с маленьким result (console/dashboard).

> [!question] 3. Зачем checkpoint?
> [!success]- Ответ
> Хранит Kafka offsets + state aggregations + progress. Без него restart = либо replay с начала (duplicate), либо loss. С ним — exactly-same work continues.

> [!question] 4. Один checkpoint на несколько streams?
> [!success]- Ответ
> НЕТ. Checkpoint — per-query. Использование одного для разных streams перепишет state. Один checkpoint dir = один query lifetime. Не удаляй без понимания.

> [!question] 5. Micro-batch vs continuous?
> [!success]- Ответ
> Micro-batch (default): trigger every N sec, latency 100ms–sec, robust. Continuous (experimental): latency ~1ms но ограниченный set операций. 95% prod = micro-batch.

> [!question] 6. Дубли после restart — типичная причина?
> [!success]- Ответ
> Checkpoint потерян (или удалён, или /tmp очистился). Stream начинает с startingOffsets=earliest → replay. Fix: idempotent sink (Delta/Iceberg MERGE), deduplication step, или надёжный FS для checkpoint (S3).

> Confidence после: __ / 6
