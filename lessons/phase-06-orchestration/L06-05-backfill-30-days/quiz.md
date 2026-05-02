# Quiz — L06-05 Backfill 30 days

> Confidence до: __ / 5

> [!question] 1. Команда CLI для backfill окна 2026-04-01..2026-04-30?
> [!success]- Ответ
> `airflow dags backfill <dag_id> --start-date 2026-04-01 --end-date 2026-04-30 --reset-dagruns`. Reset нужен если хочешь перезаписать существующие run'ы.

> [!question] 2. Idempotent vs destructive backfill?
> [!success]- Ответ
> Idempotent: task атомарно перезаписывает partition (delete_matching). Backfill безопасен. Destructive: SCD2/append/materialized — может потерять историю. Перед: snapshot + согласование.

> [!question] 3. Зачем pools при backfill?
> [!success]- Ответ
> Ограничивают параллелизм к shared resources (API партнёра, БД). DAG может иметь max_active_runs=10, но pool="api_partner" со slots=3 → к API максимум 3 одновременных запроса.

> [!question] 4. Backfill упал на 17 партиции из 30. Recovery?
> [!success]- Ответ
> `airflow dags backfill --start-date 2026-04-17 --end-date 2026-04-30 --reset-dagruns` — продолжить с upавшего дня. Или `--rerun-failed-tasks` чтобы только failed retry'ить.

> [!question] 5. Что делает `max_active_runs` и почему важно при backfill?
> [!success]- Ответ
> Ограничивает количество одновременно бегущих DAG-runs. По умолчанию 16. Для backfill 30 дней с тяжёлыми тасками выставь 2-4 чтобы не положить downstream/API/scheduler.

> [!question] 6. Какие 7 секций обязательны в backfill runbook'е?
> [!success]- Ответ
> Trigger / Window (с TZ) / Pre-flight checks / Steps / Validation / Rollback / Resume. Пишется ДО backfill'а, не во время.

> Confidence после: __ / 5
