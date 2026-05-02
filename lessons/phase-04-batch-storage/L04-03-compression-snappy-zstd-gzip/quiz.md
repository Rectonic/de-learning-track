# Quiz — L04-03 Compression

> Confidence до: __ / 5

> [!question] 1. Snappy default — почему?
> [!success]- Ответ
> Очень быстрый encode/decode, ratio ~3×. Подходит для hot analytics: query latency не растёт, экономит ~70% storage vs uncompressed.

> [!question] 2. Когда zstd vs snappy?
> [!success]- Ответ
> zstd-3: balanced — лучше ratio (~4×) при slight write CPU cost. zstd-9: archive (cold). snappy: hot zone, low query latency.

> [!question] 3. Gzip — когда не используй?
> [!success]- Ответ
> Не для analytics: read CPU выше, ratio как у zstd, но без преимуществ. Только для legacy compatibility (старый Hive cluster).

> [!question] 4. Compression — main trade-off?
> [!success]- Ответ
> CPU vs IO. Сильнее compression → меньше IO (особенно critically на S3), но больше CPU на encode/decode. Decision: где bottleneck.

> [!question] 5. 50TB S3 → -30% storage?
> [!success]- Ответ
> Re-write snappy → zstd-9. Ratio с 3× до 5× — ~40% saving. One-time backfill job. ADR документирует decision.

> Confidence после: __ / 5
