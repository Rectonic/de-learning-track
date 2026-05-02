# Quiz — L05-07 Seeds

> Confidence до: __ / 5

> [!question] 1. Seed — что это?
> [!success]- Ответ
> CSV в `seeds/` → table при `dbt seed`. Версионируется git. Static reference (<1000 rows): country codes, currency rates, status mappings.

> [!question] 2. Когда seed vs ingestion?
> [!success]- Ответ
> Seed: small static reference, changes rarely, OK to commit. Ingestion: dynamic data, large volume, daily updates, не в git.

> [!question] 3. column_types зачем?
> [!success]- Ответ
> dbt инfers types из CSV — может ошибаться (varchar instead of date). Explicit types предотвращают subtle bugs.

> [!question] 4. dbt seed --full-refresh?
> [!success]- Ответ
> Truncate + reload. Default seed APPENDS если row mismatch — может дать duplicates. После CSV change всегда `--full-refresh`.

> [!question] 5. Tests на seeds?
> [!success]- Ответ
> Same syntax как для models в `_seeds.yml`. `not_null`, `unique`, `accepted_values`. Проверка integrity reference data.

> [!question] 6. NOT seed cases?
> [!success]- Ответ
> Sales (daily change), user tables (>10K), PII/secrets, anything с regular updates outside git workflow.

> Confidence после: __ / 5
