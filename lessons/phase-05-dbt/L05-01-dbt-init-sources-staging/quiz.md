# Quiz — L05-01 dbt init

> Confidence до: __ / 5

> [!question] 1. Зачем staging layer в dbt?
> [!success]- Ответ
> Изоляция renames/casts от business logic. Один stg_X model на каждую source table. Marts уже работают с clean column names и types — не повторяют cast логику.

> [!question] 2. `ref()` vs hard-coded table?
> [!success]- Ответ
> `ref()` строит DAG: dbt знает upstream model. Auto run order, schema portable (dev/prod), `--select +fct_orders` работает. Hard-coded = no DAG, fragile.

> [!question] 3. `source()` зачем?
> [!success]- Ответ
> Декларирует «вот это raw input, не dbt-managed». Позволяет freshness checks, lineage до source, separates dbt project от bronze ingestion.

> [!question] 4. Materialization view vs table — для staging что?
> [!success]- Ответ
> View для staging (cheap, всегда current, нет storage). Table для marts (быстрый read, persisted). Incremental — для big fact tables (см. L05-03).

> [!question] 5. profiles.yml — где хранится?
> [!success]- Ответ
> Default `~/.dbt/profiles.yml` (вне проекта, не в git, может содержать creds). В CI часто env vars + render template.

> [!question] 6. dbt_project.yml `models:` block что делает?
> [!success]- Ответ
> Configures default for all models в директории. `+materialized`, `+schema`, `+tags` propagate к моделям. Override в model file через `{{ config(...) }}`.

> Confidence после: __ / 5
