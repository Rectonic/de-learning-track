# Quiz — L02-02 Idempotency и manifest

> Confidence до: __ / 5

> [!question] 1. Что значит idempotent на математическом уровне?
> [!success]- Ответ
> `f(f(x)) == f(x)`. Запустить дважды = то же состояние что после первого запуска. В DE — повторный run pipeline даёт тот же набор данных, не дублирует и не теряет.

> [!question] 2. Назови 3 механизма idempotency в pipeline
> [!success]- Ответ
> (1) Deterministic naming — куда пишем, не зависит от часов; (2) Atomic ops — temp + rename, либо целиком, либо никак; (3) Manifest — отдельный файл, говорящий «эта работа выполнена», для skip.

> [!question] 3. Что не так с `f"orders_{datetime.now().isoformat()}.parquet"`?
> [!success]- Ответ
> Каждый retry создаёт новый файл. Через 5 рестартов в директории 5 файлов с дублирующимися данными. Решение: deterministic путь по партиции (`load_date=YYYY-MM-DD/orders.parquet`).

> [!question] 4. Почему manifest пишется ПОСЛЕ данных, не ДО?
> [!success]- Ответ
> Manifest означает «успешно завершено». Если пишешь до — при сбое manifest скажет success, а данных не будет; downstream решит, что всё ок, и пропустит partition. Только после атомарной записи данных — обновляй manifest.

> [!question] 5. Поля manifest, которые обязательны
> [!success]- Ответ
> run_id (deterministic), status (running/success/failed), started_at, completed_at, rows_written, files[] (path, size, checksum). Опционально: source_state для incremental, errors для failed runs.

> [!question] 6. Чем отличаются idempotent vs at-least-once vs at-most-once?
> [!success]- Ответ
> Idempotent — повторный запуск = то же состояние. At-least-once — данные точно есть, возможно лишние (требует dedup). At-most-once — могут потеряться (НИКОГДА в DE-pipelines, теряет факты).

> [!question] 7. Что такое atomic rename и почему важно?
> [!success]- Ответ
> POSIX-rename на одной filesystem атомарен: файл либо есть на новом месте, либо ещё на старом, никогда не «частично». Это даёт write-idempotency: запись через .tmp + rename — либо валидный полный файл, либо его нет вовсе.

> [!question] 8. Как обработать manifest со status='running' при следующем запуске?
> [!success]- Ответ
> Зависит от policy. Простой вариант: считать stale через timeout (>1h) и retry. Production: distributed lock (Redis, S3 conditional put), или ожидать другой process. В сomplexity tradeoff лучше начать с timeout-fallback, добавить lock когда concurrent runs реально возможны.

> Confidence после: __ / 5
