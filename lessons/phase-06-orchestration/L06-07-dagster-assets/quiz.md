# Quiz — L06-07 Dagster assets

> Confidence до: __ / 5

> [!question] 1. Asset vs Task — главная разница?
> [!success]- Ответ
> Task = "что запустить" (job-thinking, Airflow). Asset = "какие данные продюсируются" (data-thinking, Dagster). Asset-граф первичен — lineage заявлен в коде, не выведен.

> [!question] 2. Как Dagster выводит зависимости?
> [!success]- Ответ
> Из имён аргументов функции. `@asset def silver(bronze: DF)` означает silver зависит от asset'а с именем `bronze`. Тип проверяется при materialization.

> [!question] 3. Что такое IO Manager?
> [!success]- Ответ
> Компонент, который решает, куда положить return-значение `@asset`. Default — pickle на disk (только dev). Prod: parquet_io_manager (S3), snowflake_io_manager, etc. Отделяет логику от storage.

> [!question] 4. Когда выбрать Airflow, когда Dagster?
> [!success]- Ответ
> Airflow: time-series ETL, широкая экосистема providers, MWAA. Dagster: analytics/ML assets, нужен встроенный catalog + lineage, asset-thinking. Не "лучше", а другой угол.

> [!question] 5. Что показывает Asset Catalog?
> [!success]- Ответ
> Список всех assets с lineage-графом, last-materialized timestamp, metadata (rowcount, schema), failures, ad-hoc materialization. Встроенный data catalog — фича Dagster, нет в Airflow без плагинов.

> [!question] 6. dagster-dbt интеграция что делает?
> [!success]- Ответ
> Каждая dbt модель = Dagster asset нативно (через manifest или dbt source-tree). Аналог Cosmos для Airflow, но проще в setup'е и более глубоко интегрировано (asset metadata, lineage в Asset Catalog).

> Confidence после: __ / 5
