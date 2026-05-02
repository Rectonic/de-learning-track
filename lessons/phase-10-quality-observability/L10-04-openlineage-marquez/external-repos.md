# External repos — L10-04

1. **[OpenLineage/OpenLineage](https://github.com/OpenLineage/OpenLineage)** — основной репо. `integration/python/` для manual emit, `integration/airflow/` для провайдера, `integration/dbt/` для wrapper, `integration/spark/` для listener. Читай `spec/OpenLineage.json` — это и есть стандарт.
2. **[MarquezProject/marquez](https://github.com/MarquezProject/marquez)** — reference backend. `docker/up.sh` поднимает API + UI + Postgres. Смотри `docker-compose.yml` — основа для своего sandbox.
3. **[datahub-project/datahub](https://github.com/datahub-project/datahub)** — production-grade catalog с поддержкой OL receiver. Тяжёлый, но стандарт в крупных компаниях.
4. **[open-metadata/OpenMetadata](https://github.com/open-metadata/OpenMetadata)** — альтернатива DataHub с акцентом на data quality + lineage. Более лёгкий стартап.
5. **[apache/airflow](https://github.com/apache/airflow/tree/main/providers/openlineage)** — `providers/openlineage/` директория. Читай `extractors/` чтобы понять как Airflow мапит operator → OL job/dataset.
