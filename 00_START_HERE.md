# Start Here

## Для кого трек

Ты уже аналитик: понимаешь метрики, BI, таблицы, SQL на рабочем уровне. Цель - стать Data Engineer, который умеет не только написать запрос, но и построить, протестировать, запустить, мониторить и защищать pipeline.

Трек закрывает пробел между аналитической работой и production engineering:

- инженерная среда: Git, Linux, Docker, CI;
- production Python;
- SQL и data modeling на уровне warehouse;
- ingestion, idempotency, backfill, replay;
- dbt и analytics engineering;
- Airflow/Dagster orchestration;
- Spark и lakehouse;
- Kafka/streaming;
- cloud, IaC, IAM, cost;
- data quality, observability, lineage;
- system design и operational thinking.

## Выбери темп

18 месяцев, 8-12 часов в неделю:

- лучший вариант, если работаешь full-time;
- достаточно времени на глубокие проекты, повторение, code review и capstone;
- меньше риска "знать названия, но не уметь руками".

12 месяцев, 12-18 часов в неделю:

- можно сжать, если уже силен в SQL/Python;
- некоторые advanced темы идут обзорно;
- capstone меньше, но все равно должен быть воспроизводимым.

## Основной домен курса

Используй один сквозной учебный бизнес-домен: `Retail 360`.

Сущности:

- customers;
- orders;
- order_items;
- payments;
- products;
- inventory;
- web/mobile events;
- support tickets;
- marketing campaigns;
- refunds;
- shipments.

Почему один домен лучше:

- ты не тратишь силы на новый контекст каждую фазу;
- данные постепенно усложняются;
- проекты соединяются в одну платформу;
- финальный capstone выглядит как цельный продукт.

## Как приступать к каждой фазе

1. Прочитай outcomes фазы в [[01_COURSE_MAP]].
2. Выбери 1-2 основных ресурса из [[05_RESOURCE_MAP]], не больше.
3. До просмотра лекций запиши, что уже знаешь и где ожидаешь сложность.
4. После каждого блока делай маленький lab.
5. В конце недели обновляй проект, а не только заметки.
6. В конце фазы проводи design review: объясни архитектуру, риски, backfill, failure modes, cost.

## Правило ресурсов

Каждый ресурс получает роль:

- `Spine` - ведет тебя через тему, например Data Engineering Zoomcamp или dbt Learn.
- `Reference` - официальная документация для точных деталей.
- `Practice` - упражнения, labs, задачи.
- `Depth` - книга/длинное чтение для mental models.
- `Review` - вопросы, mock interview, code review.

Не пытайся пройти все ресурсы. Для каждой темы достаточно:

- 1 spine;
- 1 official reference;
- 1 practice set;
- 1 project deliverable.

## Еженедельный ритм

Минимум:

- 2 coding/lab sessions по 60-90 минут;
- 1 project session на 2-3 часа;
- 1 review/retrieval session на 60 минут;
- 5-10 карточек на повторение, только из реальных ошибок и важных различий.

Идеально:

- 5 SQL/Python/Spark/Kafka drills;
- 1 debugging lab;
- 1 PR/code review;
- 1 NotebookLM grounded review;
- 1 weekly retro.

## Что считать прогрессом

Прогрессом считается только evidence:

- работающий код;
- passing tests;
- понятный README;
- архитектурная записка;
- воспроизводимый запуск;
- логи и метрики;
- data quality checks;
- закрытые gaps;
- сильный устный ответ без заметок.

Не считается прогрессом:

- "посмотрел курс";
- "прочитал статью";
- "сохранил ссылку";
- "понял вроде";
- "ИИ объяснил".

## Первая неделя

Цель первой недели - не учить все сразу, а развернуть систему.

Сделай:

1. Создай GitHub репозиторий `retail-360-data-platform`.
2. Создай локальные папки: `data/raw`, `data/processed`, `src`, `tests`, `docs`, `notes`.
3. Настрой Python environment и `pytest`.
4. Подними Postgres или DuckDB.
5. Скачай или сгенерируй маленький retail dataset.
6. Напиши первый pipeline: CSV -> clean table -> simple mart.
7. Создай первые notes по шаблонам из `templates/`.
8. Проведи первый AI code review.

Результат недели: проект запускается одной командой, есть README, тест, 3-5 заметок и первый gap log.

