# Quiz — L04-01 Raw zone & manifest

> Confidence до: __ / 5

> [!question] 1. Почему raw zone immutable?
> [!success]- Ответ
> Single source of truth. Любой bug в bronze/silver/gold чинится re-derive из raw. Если raw mutable — bug может стать permanent data loss + теряется audit trail.

> [!question] 2. Зачем `run_id=` в layout?
> [!success]- Ответ
> Идентификация конкретного ingestion run. Re-run при ошибке создаёт новый run_id, старый остаётся как audit. Можно atomically «переключить» downstream на новый run_id.

> [!question] 3. Почему manifest пишется последним?
> [!success]- Ответ
> Atomic commit: пока `_MANIFEST.json` не появился — run считается incomplete. Downstream pipeline проверяет наличие manifest перед чтением — защита от partial writes.

> [!question] 4. Что входит в Hive-style partitioning и зачем?
> [!success]- Ответ
> `key=value` в путях (`ingested_date=2026-04-28`). DuckDB/Athena/Spark парсят автоматически и используют как column для filter pushdown. Не нужно явно загружать дату — она в пути.

> [!question] 5. Как идемпотентно re-run раздачу за вчера?
> [!success]- Ответ
> Новый `run_id=` под `ingested_date=YYYY-MM-DD`. Manifest пишется finally. Downstream выбирает latest committed run_id для этой даты. Старые run_id остаются для audit.

> [!question] 6. Что обязательно в manifest?
> [!success]- Ответ
> run_id, source, dataset, ingested_at, logical_window (data range), row_count, byte_count, files[], schema_version, tool_version, status.

> [!question] 7. Bug в raw — что делаешь?
> [!success]- Ответ
> НЕ трогаешь raw. Старый run остаётся. Фиксишь bronze (cast/transform). Документируешь в post-mortem с ссылкой на bad run_id. Audit trail сохранён.

> Confidence после: __ / 5
