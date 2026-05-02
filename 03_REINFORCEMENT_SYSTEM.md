# Reinforcement System

Система нужна, чтобы не путать знакомство с темой с владением. В Data Engineering это особенно важно: человек может знать слова `Kafka`, `Spark`, `Airflow`, но не уметь восстановить pipeline после partial failure.

## 4 артефакта для каждой темы

Каждая тема закрывается только после 4 артефактов:

1. Concept note в Obsidian.
2. Retrieval cards.
3. Runnable artifact.
4. Interview proof.

Пример для `Airflow retries`:

- concept note: retries, idempotency, retry delay, failure modes;
- retrieval cards: "почему retry может создать дубли?";
- runnable artifact: DAG task, который можно безопасно перезапустить;
- interview proof: 60-second answer plus 5 follow-ups.

## Vault структура

```text
00_Inbox/
10_Concepts/
  SQL/
  Python/
  Data Modeling/
  Warehousing/
  Spark/
  Airflow/
  Kafka/
  dbt/
  Cloud/
  Data Quality/
20_Labs/
30_Projects/
40_Interview Bank/
50_Code Reviews/
60_Retrospectives/
70_Sources/
80_Gap Log/
90_Templates/
```

## Ежедневный ритуал

Полная версия: 75-120 минут.

1. 5 минут: выбрать главный gap дня.
2. 15-20 минут: retrieval без заметок.
3. 40-70 минут: deliberate practice.
4. 10-15 минут: обновить note и добавить 3-7 карточек.
5. 10 минут: AI tutor задает вопросы.
6. 3 минуты: записать metrics.

Короткая версия: 30 минут.

1. 10 минут retrieval.
2. 15 минут coding drill.
3. 5 минут gap log и 2 карточки.

## Еженедельный ритуал

2-3 часа:

1. Closed-book проверка по 1-2 темам.
2. Code review одного lab/project.
3. NotebookLM grounded review по источникам.
4. Interview round: SQL/Python/system design/debugging.
5. Weekly retro: что shipped, что сломалось, какие gaps идут дальше.

## Ежемесячный ритуал

4-6 часов:

1. Mock interview:
   - 45 минут system design;
   - 30 минут SQL/Python;
   - 30 минут debugging/data quality;
   - 15 минут self-review.
2. Capstone increment.
3. Roadmap adjustment по evidence.
4. Cleanup карточек.
5. Skill heatmap update.

## Spaced repetition intervals

```text
D0 -> D1 -> D3 -> D7 -> D14 -> D30 -> D60
```

Карточки делай из:

- ошибок;
- confusing pairs;
- production failure modes;
- команд, которые надо воспроизводить;
- коротких design trade-offs;
- interview follow-ups.

Не делай карточки из всего подряд. Карточка должна проверять активное извлечение.

## Типы карточек

### Recall

```text
Q: Что такое watermark в stream processing?
A: Механизм оценки полноты событий по event time; нужен для late data и закрытия окон.
```

### Discrimination

```text
Q: Чем backfill отличается от replay?
A: Backfill пересчитывает исторический диапазон; replay повторно прогоняет события/логи из source или stream.
```

### Application

```text
Q: В daily partitioned table пришла late data за прошлую неделю. Что проверишь?
A: Partition overwrite policy, idempotency, dedup keys, downstream dependencies, freshness SLA, audit counts, reprocessing boundaries.
```

### Failure mode

```text
Q: Почему Airflow retry может испортить данные?
A: Если task не идемпотентен: повторный insert/append создаст дубли или partial state.
```

## Skill heatmap

Оцени каждый домен 0-4:

```text
0 = не знаю
1 = узнаю термин
2 = могу объяснить
3 = могу применить в lab
4 = могу отдебажить, объяснить trade-offs и ответить на follow-ups
```

Домены:

- SQL;
- Python;
- Data modeling;
- Warehouse;
- dbt;
- Airflow/Dagster;
- Batch ingestion;
- Spark;
- Kafka/streaming;
- Cloud storage/warehouse;
- Terraform/IaC;
- CI/CD;
- Data quality;
- Observability;
- System design.

## Метрики прогресса

Веди weekly metrics:

- retrieval accuracy first attempt: target 75-85%;
- due cards completed: >90%;
- labs shipped: 2+ per week;
- project increments: 1 per week;
- code reviews: 1 per week;
- open P0/P1 gaps: decreasing;
- mock interview score: 0-3 by category.

## Code review checklist

Correctness:

- nulls;
- duplicates;
- ordering;
- time zones;
- late data;
- schema changes;
- edge cases.

Reliability:

- retries;
- idempotency;
- backfill;
- replay;
- partial failure;
- checkpointing;
- recovery.

Data quality:

- uniqueness;
- freshness;
- completeness;
- accepted values;
- referential integrity;
- anomaly checks.

Performance:

- indexes;
- partitions;
- shuffles;
- file sizes;
- skew;
- joins;
- explain plans;
- batching.

Operations:

- logging;
- metrics;
- alerts;
- SLAs/SLOs;
- lineage;
- config;
- secrets;
- runbook.

Tests:

- unit tests;
- integration tests;
- fixtures;
- bad data fixtures;
- regression cases.

## Защита от иллюзии понимания

Правила:

1. Чтение не считается прогрессом.
2. Перед запуском кода пиши prediction.
3. Retrieval только без заметок.
4. Всегда спрашивай: "Когда это решение не подходит?"
5. Для каждой темы нужен debugging scenario.
6. ИИ сначала задает вопрос, потом критикует, потом объясняет.
7. NotebookLM использовать с источниками.
8. Перед ответом ставь confidence 0-100%, потом сравнивай с correctness.
9. Повторяй тему в другом контексте: SQL -> Spark, batch -> streaming, local -> cloud.
10. "Почти правильно" считается ошибкой, если в production это дало бы data loss, duplicates или неверные метрики.

