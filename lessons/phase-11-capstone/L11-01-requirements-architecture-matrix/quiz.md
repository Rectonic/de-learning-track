# Quiz — L11-01

> Confidence до: __/5  →  после: __/5

> [!question] 1. "Нужна data-платформа для Retail 360" — это requirement?
> Если нет — что это и что нужно дополнительно?

> [!success]- Ответ
> Нет, это **запрос** (или goal). Чтобы стать requirement, нужно вытащить:
> - **F** (functional): что именно платформа должна делать (ingest каких источников, какие consumers).
> - **NFR** (non-functional): SLO/SLA, freshness, volume, cost ceiling, recovery time.
> - **C** (constraints): что не сдвинется (cloud, team size, существующие tools).
> Без этого выбор Snowflake vs Athena делается "по моде", не по обоснованию.

> [!question] 2. Чем отличаются NFR и Constraint?
> Дай пример каждого.

> [!success]- Ответ
> **NFR** = качество системы, измеримое и потенциально tradeable: "freshness <6h в 99.5% времени" — можно ослабить до 12h если cost важнее.
> **Constraint** = жёсткое ограничение, не tradeable: "AWS-only" (org commitment), "команда 3 DE" (кадровый бюджет), "Tableau как BI tool" (legacy investment).
> Путаница приводит к плохим тradeoffs: ослаблять constraint опасно, ослаблять NFR — нормально с обоснованием.

> [!question] 3. На interview спросили "почему не Snowflake?". Худший и лучший ответ.

> [!success]- Ответ
> **Худший:** "потому что дорого" / "потому что у нас Athena". Не показал что рассматривал альтернативу.
> **Лучший:** "Я рассмотрел Snowflake. На моих constraints (NFR3 cost $4000/мес, Volume 3TB) Snowflake = ~$2500/мес только storage+compute, Athena+dbt ~ $400. Я акцептил trade-off operational complexity (lifecycle, partition projection) и поставил trigger to revisit: если volume вырастет 10x или появится heavy ad-hoc — пересмотрю".
> Покажи: рассмотрел → выбрал по requirement → знаю trade-off → знаю trigger.

> [!question] 4. Сколько ADR нужно для capstone?
> Какие выбрать?

> [!success]- Ответ
> 5–7 — оптимально для 30-минутной защиты. Больше — теряешь focus, меньше — выглядит поверхностно.
> Топ кандидаты для DE capstone: 1) Storage format (Iceberg/Delta/Parquet); 2) Compute (Athena/Snowflake/DBX); 3) Orchestration (MWAA/Astronomer/Dagster); 4) Streaming (Flink/Spark Streaming); 5) Lineage backend; иногда 6) Quality framework (GE/dbt-expectations/Soda).
> Каждый ADR — нагружённое решение, влияющее на много downstream.

> [!question] 5. Какие 4 секции должна иметь архитектурная диаграмма для capstone?

> [!success]- Ответ
> По C4 модели Simon Brown:
> - **L1 Context**: внешние системы (sources, consumers, людей) + один box "наша платформа".
> - **L2 Containers**: компоненты внутри (S3 lake, Athena, dbt, Airflow). 8–12 max.
> - **L3 Components**: внутри одного container (e.g., dbt: sources/staging/marts).
> - **L4 Code**: классы/файлы. Skip для capstone.
> Для defense достаточно L1+L2; L3 на follow-up.

> [!question] 6. В матрице у тебя 30 строк. Как выбрать 5 для глубокого ADR?

> [!success]- Ответ
> Критерии: 1) **Reversibility cost** — насколько дорого поменять решение через год (storage format — дорого). 2) **Blast radius** — на сколько компонентов влияет (orchestration — на все). 3) **Money impact** — compute-выбор может в 5x менять monthly bill. 4) **Team learning curve** — Flink vs Spark = недели тренинга. 5) **Lock-in risk** — Snowflake vs Athena.
> Решения которые **дёшево менять и узко влияют** — не нуждаются в ADR.
