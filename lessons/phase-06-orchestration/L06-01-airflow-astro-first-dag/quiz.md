# Quiz — L06-01 Airflow Astro первый DAG

> Confidence до: __ / 5

> [!question] 1. Что такое `data_interval_start` и `data_interval_end`?
> [!success]- Ответ
> Окно данных, которое DAG-Run **обрабатывает**. Для `@daily` run с logical_date 2026-04-28 это `[2026-04-27 00:00, 2026-04-28 00:00)`. Run триггерится в `data_interval_end`, обрабатывает прошлый интервал.

> [!question] 2. Что подставляет `{{ ds }}`?
> [!success]- Ответ
> `data_interval_start` в формате `YYYY-MM-DD`. Для daily run на 2026-04-28 это `2026-04-27`. Для даты самого run'а используй `{{ data_interval_end | ds }}`.

> [!question] 3. `catchup=True` vs `False` — почему default False?
> [!success]- Ответ
> True запустит все пропущенные runs от `start_date` до сегодня → может убить scheduler если start_date далеко. False = только последний запланированный run. Backfill делай явно через CLI с контролируемым окном.

> [!question] 4. Когда BashOperator vs PythonOperator/@task?
> [!success]- Ответ
> Bash: вызов внешнего CLI/скрипта (твой retail360 CLI, dbt). Python/@task: pure-Python логика, parsing, calculations, передача между tasks через XCom.

> [!question] 5. `start_date=days_ago(7)` — почему senior'ы не пишут так?
> [!success]- Ответ
> `days_ago()` динамичен (вычисляется от now()) → каждый restart scheduler меняет start_date → catchup поведение нестабильно. Всегда хардкодь: `pendulum.datetime(2024, 1, 1, tz="UTC")`.

> [!question] 6. Что Astro CLI поднимает локально?
> [!success]- Ответ
> Postgres (metastore) + scheduler + webserver + triggerer + DAG processor через docker-compose. Image — `quay.io/astronomer/astro-runtime:<version>`. Команда: `astro dev start`.

> [!question] 7. Где смотреть, почему task упал?
> [!success]- Ответ
> UI → Graph view → клик на task → Logs. Альтернатива: Gantt чтобы увидеть retry history. CLI: `astro dev logs scheduler/webserver`. В production: structured logs + OpenLineage events.

> Confidence после: __ / 5
