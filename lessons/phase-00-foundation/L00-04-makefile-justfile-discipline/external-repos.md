# External repos — L00-04

1. **[casey/just](https://github.com/casey/just)** — just сам по себе. README хорошо объясняет, что такое command runner и чем отличается от make. Полезный раздел: `Recipes` и `Recipe Parameters`.
2. **[mozilla/telemetry-airflow](https://github.com/mozilla/telemetry-airflow)** — production Airflow-репо Mozilla. Открой их корневой Makefile: увидишь, как используется make для оркестрации docker-сборок и тестов в реальной DE-команде.
3. **[GoogleCloudPlatform/professional-services](https://github.com/GoogleCloudPlatform/professional-services)** — много примеров Makefile в подпроектах. Ищи pattern `tools/`, `examples/dataflow/`. Полезно увидеть, как один корневой Makefile делегирует в подмодули.
4. **[ClickHouse/ClickHouse](https://github.com/ClickHouse/ClickHouse)** — посмотри их Makefile в корне (build, test, packaging targets). Это «build system, не command runner» — хороший контраст.
