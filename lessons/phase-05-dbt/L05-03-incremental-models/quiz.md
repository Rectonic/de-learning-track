# Quiz — L05-03 Incremental models

> Confidence до: __ / 5

> [!question] 1. Зачем incremental?
> [!success]- Ответ
> Full refresh большой fact table занимает long. Incremental — только новые/changed rows. ×10–100 быстрее на больших таблицах.

> [!question] 2. `is_incremental()` что делает?
> [!success]- Ответ
> True если table существует AND не `--full-refresh`. Используется в Jinja `{% if %}` для conditional WHERE → дельта вместо full scan.

> [!question] 3. Strategies?
> [!success]- Ответ
> `append`: INSERT без dedup. `merge`: upsert by unique_key (Snowflake/BQ/DuckDB). `delete+insert`: Postgres. `insert_overwrite`: by partition (Spark/BQ).

> [!question] 4. Late-arriving rows — что делать?
> [!success]- Ответ
> Lookback window: `where event_time > max(event_time) - interval '3 hours'`. Trade-off: miss vs re-process. Type: 3h–7d depending on event lateness pattern.

> [!question] 5. `--full-refresh` зачем?
> [!success]- Ответ
> Полностью пересоздаёт incremental table. Use когда: schema change, bug fix в логике, начинаем с clean state.

> [!question] 6. `on_schema_change` варианты?
> [!success]- Ответ
> ignore (default), append_new_columns, sync_all_columns (add+drop), fail. Production обычно `sync_all_columns`.

> [!question] 7. append + unique_key — что не так?
> [!success]- Ответ
> append IGNORES unique_key. Будут duplicates на re-runs. Для upsert — `merge` (или `delete+insert` на Postgres).

> Confidence после: __ / 5
