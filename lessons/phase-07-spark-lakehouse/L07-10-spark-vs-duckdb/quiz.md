# Quiz — L07-10 Spark vs DuckDB

> Confidence до: __ / 5

> [!question] 1. Решающее правило выбора?
> [!success]- Ответ
> data_size < 100GB AND single-machine OK AND read-heavy → DuckDB. data_size > 1TB OR streaming OR concurrent writers → Spark. В середине — benchmark.

> [!question] 2. Почему Spark медленнее на small data?
> [!success]- Ответ
> JVM startup overhead, shuffle между partitions (даже local[*]), Catalyst-планирование. На <1GB время старта доминирует над временем работы. DuckDB in-process → старт <100ms.

> [!question] 3. Когда DuckDB — правильный выбор?
> [!success]- Ответ
> 1) Local analytics Parquet < 100GB. 2) dbt-duckdb в CI. 3) Notebook EDA. 4) Athena-локально (read из S3 с pruning). Везде где single-process column engine хватает.

> [!question] 4. Когда Spark — незаменим?
> [!success]- Ответ
> 1) Distributed compute > 1 машина. 2) Structured Streaming. 3) Concurrent writers с Iceberg/Delta MERGE. 4) Cluster ML (Spark MLlib). Любой workload с requirement scale-out.

> [!question] 5. Honest benchmark — что сравнивать?
> [!success]- Ответ
> Wall time (включая startup), peak RAM, cost (compute time × instance type). Одинаковый input (Parquet), одинаковый запрос. Минимум 3 прогона + median. Документировать в `benchmarks/`.

> Confidence после: __ / 5
