# Quiz — L10-04

> Confidence до: __/5  →  после: __/5

> [!question] 1. Что такое `Run`, `Job`, `Dataset` в OpenLineage?
> Дай определение каждого и пример из Retail 360.

> [!success]- Ответ
> - **Job** — код/трансформация. `namespace=airflow://retail360-dev, name=transform_orders`.
> - **Run** — одно выполнение Job. UUID + eventType (START/COMPLETE/FAIL/ABORT) + timestamp. Один и тот же `runId` присутствует и в START, и в COMPLETE — Marquez их сшивает.
> - **Dataset** — таблица/файл/топик. `namespace=s3://retail360-bronze, name=orders`. Job имеет `inputs: [Dataset]` и `outputs: [Dataset]`.

> [!question] 2. Чем OpenLineage отличается от каталога вроде DataHub/Amundsen?
> Когда что выбирать?

> [!success]- Ответ
> OpenLineage — **протокол сбора** (как именно job сообщает о runs/lineage). Marquez/DataHub/OpenMetadata — **backends/каталоги**, которые могут принимать OL-события. Каталог отвечает на "найди мне таблицу с email" (поиск + ownership + tags). Lineage отвечает на "что upstream/downstream от X" (граф зависимостей). В реальности часто связка: эмитим OL → принимает DataHub, который и каталог, и lineage UI.

> [!question] 3. Зачем `dbt-ol` обёртка, если у dbt есть свой docs site?
> Почему нельзя просто использовать `dbt docs generate`?

> [!success]- Ответ
> `dbt docs` показывает lineage **только внутри dbt-проекта** и только статически. Не знает: что upstream от sources (какой Airflow task их пишет), что downstream от exposures (BI-дашборды), и не имеет таймлайна runs (когда последний раз обновлялось). `dbt-ol` парсит `manifest.json` + `run_results.json` и эмитит события в общий граф, где соседи — Airflow tasks, Spark jobs, ingest pipelines. Cross-tool lineage невозможен через `dbt docs`.

> [!question] 4. У тебя ETL не имеет встроенной OpenLineage интеграции. Минимальный план эмита событий из Python?
> Какие 2 события обязательны и в каком порядке?

> [!success]- Ответ
> 1. Сгенерировать `runId = uuid4()` **до** начала работы.
> 2. POST `eventType=START` с `inputs`, `outputs`, `runId`, текущим timestamp.
> 3. Делать работу.
> 4. POST `eventType=COMPLETE` с тем же `runId` и финальным timestamp.
> 5. На исключении — POST `eventType=FAIL` с тем же `runId` + error facet.
>
> Без COMPLETE/FAIL run останется в Marquez как "running forever" — это backfill-ловушка для retries.

> [!question] 5. Marquez API упал. Что произойдёт с твоим Airflow DAG?
> Это блокирующая зависимость или нет?

> [!success]- Ответ
> По умолчанию Airflow OpenLineage provider — **fail-soft**: ошибки эмита логируются, но task не падает. Это правильное поведение: lineage — observability, а не часть critical path. Но: можно настроить `AIRFLOW__OPENLINEAGE__DISABLED=true` для kill-switch при инцидентах с Marquez. **Никогда** не делай lineage emit blocking — потеряешь availability ради observability, наоборот цели.

> [!question] 6. Видишь в UI: job `dbt.fct_orders_daily` за неделю — пять зелёных runs и два красных. Какой следующий шаг?

> [!success]- Ответ
> 1. Кликнуть на красный run → посмотреть `errorMessage` facet и stacktrace.
> 2. Сравнить schema между red и green runs (если schema-facet включён) — может быть upstream дропнул колонку.
> 3. Посмотреть upstream datasets: были ли они обновлены прямо перед failed run? Возможно schema drift.
> 4. Если паттерн "падает каждый понедельник" — backfill window ассимметрии (см. [[L04-06-backfill-idempotent-overwrite]]).
> 5. Если оба red — ловить корреляцию: тот же commit hash в `sourceCodeLocation`? Регрессия в PR.
