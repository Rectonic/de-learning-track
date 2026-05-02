# Quiz — L05-04 Snapshots & SCD2

> Confidence до: __ / 5

> [!question] 1. Snapshot — что делает?
> [!success]- Ответ
> SCD2 history of mutable source. Каждый run сравнивает source vs snapshot, expires changed rows (`dbt_valid_to=now()`), inserts новые current. Полная история changes.

> [!question] 2. timestamp vs check strategy?
> [!success]- Ответ
> timestamp: использует `updated_at` column. check: сравнивает list of `check_cols`. timestamp быстрее (single col compare), check работает без updated_at.

> [!question] 3. dbt-managed columns в snapshot?
> [!success]- Ответ
> `dbt_scd_id` (hash row version), `dbt_updated_at`, `dbt_valid_from`, `dbt_valid_to` (NULL = current).

> [!question] 4. As-of-date query?
> [!success]- Ответ
> `WHERE dbt_valid_from <= 'date' AND (dbt_valid_to IS NULL OR dbt_valid_to > 'date')`. Возвращает state на момент.

> [!question] 5. Snapshot vs incremental — когда что?
> [!success]- Ответ
> Snapshot: history mutable source (dimensions). Incremental: append-only fact accumulation. Different commands: `dbt snapshot` vs `dbt run`.

> [!question] 6. updated_at = ingested_at — почему плохо?
> [!success]- Ответ
> Каждый ingest создаёт «new version» даже если row не менялась. Сnapshot grows бесполезно. Use business updated_at или strategy `check`.

> Confidence после: __ / 5
