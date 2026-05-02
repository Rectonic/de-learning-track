# Quiz — L06-06 Cosmos

> Confidence до: __ / 5

> [!question] 1. Что Cosmos делает с `manifest.json`?
> [!success]- Ответ
> Парсит и рендерит каждую dbt модель как отдельный Airflow task. Зависимости из `ref()` превращаются в Airflow `>>`. Тесты — отдельные tasks. Результат: dbt граф виден в Airflow UI per-model.

> [!question] 2. `LoadMode.DBT_MANIFEST` vs `LoadMode.DBT_LS`?
> [!success]- Ответ
> MANIFEST: читает существующий manifest.json — быстро, но нужно его держать актуальным (CI artifact). LS: зовёт dbt ls при парсинге — медленно, но автоматически свежий. Prod = MANIFEST.

> [!question] 3. Зачем `ProfileConfig` через Airflow Connection?
> [!success]- Ответ
> Cosmos автогенерирует `profiles.yml` из Airflow Connection под капотом. Не нужно держать профиль в репо. Secrets в Airflow Variables/Connections, не в файле.

> [!question] 4. Почему BashOperator: dbt run — anti-pattern?
> [!success]- Ответ
> Один task = весь dbt: нет видимости моделей, нет per-model retry, нет lineage в Airflow. Если упала одна модель — пересобираем все. Cosmos решает все три проблемы.

> [!question] 5. 200 моделей, DAG parsing 30 сек. Что делать?
> [!success]- Ответ
> Переключиться с DBT_LS на DBT_MANIFEST с pre-built manifest.json. Уменьшить render-overhead через emit_datasets=False. Возможно — split на несколько DAG'ов по доменам.

> [!question] 6. Cosmos selectors как использовать?
> [!success]- Ответ
> В RenderConfig: `select=["tag:core"]`, `exclude=["tag:experimental"]`. Те же селекторы что в dbt CLI. Удобно для разделения DAG'ов: один на core, другой на marketing.

> Confidence после: __ / 5
