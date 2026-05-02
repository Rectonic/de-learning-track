# External Repos Catalog

92 проверенных репозитория для обучения на чужом production-коде. Все free / open-source. Сгруппированы по 14 темам, выровненным с фазами курса.

> [!tip] Как пользоваться
> Каждый урок в `lessons/` имеет свой `external-repos.md` с 3–5 репо именно по теме. Этот каталог — глобальный справочник: ищи нужную категорию, клонируй, ломай локально, чини, переноси паттерны в свой `retail-360-data-platform`.

---

## 1. End-to-end эталоны (Phase 04–11)

1. https://github.com/josephmachado/data_engineering_project_template — Airflow + Postgres + dbt + Spark + Terraform на AWS. **Эталонный шаблон pet-проекта.**
2. https://github.com/josephmachado/beginner_de_project — Airflow + Spark + Postgres + Metabase в Docker. Первый full-stack проект.
3. https://github.com/josephmachado/data_engineering_best_practices — Spark + dbt-style тесты + DQ.
4. https://github.com/danielbeach/data-engineering-practice — Python/Spark/SQL задачи.
5. https://github.com/andkret/Cookbook — The Data Engineering Cookbook.
6. https://github.com/sspaeti-com/practical-data-engineering — Airflow + Spark + dbt + Druid.
7. https://github.com/ankurchavda/streamify — streaming end-to-end.
8. https://github.com/san089/Data-Engineering-Projects — 6 крупных DE-проектов.
9. https://github.com/GokuMohandas/Made-With-ML — MLOps/DE production discipline.
10. https://github.com/GoogleCloudPlatform/professional-services — concept-applicable enterprise patterns.

## 2. dbt (Phase 05)

11. https://github.com/dbt-labs/jaffle_shop — каноничный demo, **обязательный first dbt repo**.
12. https://github.com/dbt-labs/jaffle-shop-classic — расширенная классика.
13. https://github.com/dbt-labs/dbt-utils — стандартная либа макросов.
14. https://github.com/calogica/dbt-expectations — DQ макросы.
15. https://gitlab.com/gitlab-data/analytics — production dbt-monorepo GitLab. **Production-чтение.**
16. https://github.com/dbt-labs/dbt-core — сам dbt, читать code для понимания manifest/parser.
17. https://github.com/dbt-labs/dbt-codegen — автогенерация YAML/моделей.
18. https://github.com/dbt-labs/dbt-project-evaluator — аудит project'а.
19. https://github.com/dbt-labs/mrr-playbook — subscription analytics.

## 3. Airflow (Phase 06)

20. https://github.com/apache/airflow — сам Airflow, читай `examples/` и `providers/`.
21. https://github.com/marclamberti/docker-airflow — Docker setup от Marc Lamberti.
22. https://github.com/astronomer/airflow-guides — production-паттерны Astronomer.
23. https://github.com/astronomer/airflow-data-quality-demo — DAG'и с GE и data checks.
24. https://github.com/astronomer/airflow-elt-blueprint — ELT + TaskFlow API blueprint.
25. https://github.com/apache/airflow/tree/main/airflow/example_dags — официальные примеры.
26. https://github.com/dbt-labs/airflow-dbt — dbt + Airflow интеграция.
27. https://github.com/astronomer/cosmos — современная dbt-в-Airflow либа.

## 4. Spark / PySpark (Phase 07)

28. https://github.com/apache/spark/tree/master/examples — официальные примеры.
29. https://github.com/databricks/Spark-The-Definitive-Guide — код к книге.
30. https://github.com/databricks/learning-spark-v2 — код к Learning Spark 2nd ed.
31. https://github.com/databricks/notebook-best-practices — testing, packaging.
32. https://github.com/spark-examples/pyspark-examples — DataFrame API cookbook.
33. https://github.com/MrPowers/quinn — PySpark тестирование.
34. https://github.com/MrPowers/spark-style-guide — style guide.
35. https://github.com/awesome-spark/awesome-spark — каталог Spark-ресурсов.

## 5. Kafka (Phase 08)

36. https://github.com/confluentinc/examples — Kafka, ksqlDB, Connect, Streams.
37. https://github.com/confluentinc/kafka-streams-examples — stateful streaming.
38. https://github.com/conduktor/kafka-stack-docker-compose — **Kafka за 5 минут.**
39. https://github.com/confluentinc/demo-scene — реальные интеграции.
40. https://github.com/confluentinc/cp-all-in-one — Confluent Platform compose.
41. https://github.com/confluentinc/cp-demo — production-like security/monitoring.

## 6. Terraform (Phase 09)

42. https://github.com/terraform-aws-modules/terraform-aws-glue
43. https://github.com/terraform-aws-modules/terraform-aws-emr
44. https://github.com/terraform-aws-modules/terraform-aws-msk-kafka-cluster
45. https://github.com/terraform-aws-modules — все модули organization.
46. https://github.com/aws-ia/terraform-aws-eks-blueprints — для Spark on K8s.
47. https://github.com/gruntwork-io/terragrunt-infrastructure-modules-example — multi-env IaC.

## 7. AWS DE-практика (Phase 09)

48. https://github.com/aws-samples/aws-glue-samples — Glue ETL, DynamicFrame, bookmarks.
49. https://github.com/aws-samples/data-lake-as-code — Lake Formation в IaC.
50. https://github.com/aws-samples/aws-serverless-data-lake-framework — SDLF production framework.
51. https://github.com/aws-samples/amazon-emr-serverless-samples — Spark без кластеров.
52. https://github.com/aws-samples/aws-mwaa-local-runner — **разработка MWAA-DAG'ов локально.**
53. https://github.com/aws-samples/data-engineering-on-aws — workshop AWS DE.

## 8. Streaming + CDC (Phase 08)

54. https://github.com/debezium/debezium-examples — CDC из Postgres/MySQL/Mongo.
55. https://github.com/apache/flink — сам Flink + examples.
56. https://github.com/ververica/flink-training — официальный training.
57. https://github.com/debezium/debezium — сам Debezium.
58. https://github.com/decodableco/examples — Flink + Kafka сценарии.

## 9. Lakehouse (Phase 07)

59. https://github.com/apache/iceberg — сам Iceberg + примеры.
60. https://github.com/delta-io/delta — Delta Lake.
61. https://github.com/delta-io/delta-examples — MERGE, OPTIMIZE, time travel.
62. https://github.com/tabular-io/iceberg-rest-image — локальный REST catalog.
63. https://github.com/dremio-hub/iceberg-getting-started — hands-on tutorial.

## 10. Data Quality / Observability (Phase 10)

64. https://github.com/great-expectations/great_expectations — GE с tutorials.
65. https://github.com/OpenLineage/OpenLineage — lineage из коробки.
66. https://github.com/MarquezProject/marquez — metadata/lineage backend.
67. https://github.com/awslabs/deequ — DQ на Spark от AWS Labs.
68. https://github.com/sodadata/soda-core — open-source DQ, SodaCL.
69. https://github.com/datahub-project/datahub — metadata catalog.

## 11. Free курсы как репо (все фазы)

70. https://github.com/DataTalksClub/data-engineering-zoomcamp — **обязателен.** Terraform + Airflow + dbt + Spark + Kafka.
71. https://github.com/DataTalksClub/mlops-zoomcamp — MLOps пересекается с DE по CI/CD.
72. https://github.com/DataTalksClub/stream-processing-zoomcamp — PyFlink streaming.
73. https://github.com/DataTalksClub/machine-learning-zoomcamp — понимание ML-нагрузок.
74. https://github.com/DataTalksClub/llm-zoomcamp — vector DB, RAG.
75. https://github.com/DataExpert-io/data-engineer-handbook — Zach Wilson 6-week bootcamp.

## 12. Подготовка к собесу (Phase 11)

76. https://github.com/donnemartin/system-design-primer — **главный repo по System Design.**
77. https://github.com/igorbarinov/awesome-data-engineering — каталог инструментов.
78. https://github.com/DataExpert-io/data-engineer-handbook — handbook + roadmap.
79. https://github.com/mrinal1704/SQL-Leetcode-Challenge — LeetCode SQL.
80. https://github.com/xoraus/CrackingTheSQLInterview — SQL-собеседования.
81. https://github.com/donnemartin/data-science-ipython-notebooks — Python/Spark/SQL/AWS.
82. https://github.com/alirezadir/Machine-Learning-Interviews — ML+DE интерфейс.

## 13. Production handbooks (production-чтение)

83. https://gitlab.com/gitlab-data/analytics — публичный data-monorepo GitLab.
84. https://github.com/mozilla/bigquery-etl — production ETL Mozilla.
85. https://github.com/mozilla/telemetry-airflow — Mozilla DAG'и.
86. https://github.com/Netflix/metaflow — Netflix workflow framework.
87. https://github.com/airbnb/knowledge-repo — Airbnb publishing knowledge.

## 14. Готовые datasets + docker-комбо

88. https://github.com/conduktor/kafka-stack-docker-compose — Kafka стек одной командой.
89. https://github.com/aws-samples/aws-glue-samples — datasets + Glue jobs.
90. https://github.com/awesomedata/awesome-public-datasets — каталог открытых данных.
91. https://github.com/big-data-europe/docker-hadoop — Hadoop/Hive/Spark локально.
92. https://github.com/jplane/pyspark-devcontainer — VS Code devcontainer с PySpark.

---

## Принцип учёбы на чужом коде

1. Клонируй, разверни локально (`docker compose up -d`), прогони happy path.
2. Сломай специально (удали колонку, поменяй порт, выруби сервис) — почини.
3. Изучай **commits и PR'ы**, не только финальный код — там видна эволюция и обсуждения.
4. На каждый репо заводи concept-note в `10_Concepts/` (см. [[templates/concept-note]]).
5. Минимум 1 паттерн скопируй в свой `retail-360-data-platform`.
