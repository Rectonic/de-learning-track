# AI and NotebookLM Playbook

ИИ разрешен и поощряется. Но роль ИИ - не заменить обучение, а ускорить диагностику, углубить понимание и создать качественную обратную связь.

## Правило 3 шагов

1. Сначала твоя попытка.
2. Потом AI critique.
3. Потом корректировка и повторная проверка.

Если сразу просить "объясни мне тему", легко получить иллюзию понимания. Лучше просить ИИ допрашивать, проверять, искать gaps и давать упражнения.

## NotebookLM: как создать источниковую базу

Создай отдельные notebooks:

- `DE Core Concepts`;
- `SQL and Data Modeling`;
- `Python and Ingestion`;
- `dbt and Analytics Engineering`;
- `Airflow or Dagster`;
- `Spark and Lakehouse`;
- `Kafka and Streaming`;
- `Cloud and IaC`;
- `Quality and Observability`;
- `Capstone Design`.

Загружай туда:

- официальные docs страницами или PDF;
- главы/конспекты из книг, если у тебя есть легальный доступ;
- свои notes;
- README проектов;
- ADRs;
- incident postmortems;
- course notes.

Не загружай случайные статьи без отбора. NotebookLM полезен, когда источники качественные.

## NotebookLM grounded review prompt

```text
Используя только загруженные источники, проверь мое понимание темы <topic>.

1. Сформулируй 10 ключевых принципов.
2. Для каждого укажи источник.
3. Найди типичные misconceptions.
4. Дай 5 scenario-based вопросов.
5. Отметь, какие темы мне нужно проверить практикой, а не чтением.

После этого задай мне вопросы по одному. Не показывай ответы, пока я не отвечу.
```

## AI Socratic tutor

```text
Ты мой AI-тьютор по Data Engineering. Работай сократически.
Задавай один вопрос за раз. Не давай полный ответ, пока я не сделал попытку.

После моего ответа оцени по шкале 0-3:
0 = не понимаю
1 = узнаю термин, но не могу применить
2 = могу объяснить, но путаюсь в edge cases
3 = могу применить и объяснить trade-offs

Тема: <topic>
Цель уровня: <junior/middle/senior>
Начни с диагностического вопроса.
```

## Closed-book проверка

```text
Проведи closed-book проверку по теме <topic>.
Дай 10 вопросов:
- 3 concept;
- 3 application;
- 2 debugging;
- 2 interview follow-up.

Не показывай ответы сразу. После моих ответов найди gaps, классифицируй их и предложи 3 drills.
```

## Deliberate practice generator

```text
Создай deliberate practice plan по теме <topic>.

Мне нужны 5 упражнений возрастающей сложности.
Для каждого:
- цель;
- входные данные;
- ограничения;
- pass/fail criteria;
- частые ошибки;
- как усложнить после успеха.
```

## Senior DE code review

```text
Сделай ревью этого решения как senior Data Engineer.

Ищи:
- data loss;
- duplicates;
- idempotency problems;
- schema evolution issues;
- retry/backfill risks;
- partitioning/performance issues;
- missing tests;
- missing observability;
- unclear operational behavior.

Верни findings по severity P0-P3 и конкретные исправления.
```

## Mock interviewer

```text
Ты собеседователь на Middle Data Engineer.
Проведи интервью по теме <topic>.
Задавай один вопрос за раз.
После каждого ответа задай follow-up.
Оцени: correctness, depth, trade-offs, clarity.
В конце дай hiring signal и top 5 gaps.
```

## Architecture review

```text
Проведи architecture review моего data pipeline.

Контекст:
<sources, latency, consumers, data quality, cost, cloud/local constraints>

Проверь:
- ingestion strategy;
- storage layout;
- transformations;
- orchestration;
- data quality gates;
- backfill/replay;
- observability;
- security/IAM;
- cost;
- operational recovery.

Для каждого риска дай severity, evidence needed, recommended fix.
```

## Gap diagnosis

```text
Вот мои ошибки, failed cards и review findings:
<paste>

Классифицируй пробелы:
- concept;
- implementation;
- debugging;
- performance;
- system design;
- communication.

Для каждого gap дай smallest possible drill и pass criterion.
```

## Как использовать ИИ при чтении ресурсов

Правильный процесс:

1. Открой ресурс и сам прочитай короткий раздел.
2. Закрой ресурс.
3. Напиши объяснение своими словами.
4. Попроси ИИ найти ошибки и gaps.
5. Попроси 3 упражнения.
6. Сделай одно упражнение.
7. Запиши карточки только из ошибок.

Плохой процесс:

1. "Суммаризируй мне всю документацию".
2. Сохранить summary.
3. Считать тему закрытой.

## AI usage by phase

Фаза 1 SQL:

- генерировать dirty datasets;
- создавать business questions;
- проверять query reasoning;
- проводить EXPLAIN discussion.

Фаза 2 Python:

- делать code review;
- генерировать failure scenarios;
- проверять tests;
- объяснять exceptions/logging trade-offs.

Фаза 5 dbt:

- искать missing tests;
- проверять model layering;
- генерировать docs critique;
- устраивать lineage mystery.

Фаза 6 orchestration:

- проводить incident simulation;
- проверять idempotency;
- задавать backfill questions.

Фаза 7 Spark:

- объяснять query plans;
- создавать skew scenarios;
- проверять performance notes.

Фаза 8 streaming:

- генерировать late/duplicate event cases;
- задавать offset/replay questions;
- проверять event schema.

Фаза 11 capstone:

- проводить full design review;
- играть роль skeptical stakeholder;
- играть роль SRE/on-call reviewer;
- играть роль hiring interviewer.

