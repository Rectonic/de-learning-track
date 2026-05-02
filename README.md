# Data Engineering Track for Analysts

Дата среза: 2026-04-26.

Это Obsidian-ready vault для перехода аналитика в Data Engineering от базового уровня до уверенного junior+/middle. Трек рассчитан на 12-18 месяцев и построен вокруг практики: каждая тема закрывается проектом, лабораторными заданиями, проверкой понимания и артефактом портфолио.

## Как читать

1. Начни с [[00_START_HERE]].
2. Затем открой [[01_COURSE_MAP]] и выбери темп: 12 или 18 месяцев.
3. По каждой фазе работай в цикле: ресурс -> lab -> проект -> review -> retrieval.
4. Используй [[03_REINFORCEMENT_SYSTEM]] каждую неделю, иначе курс превратится в потребление контента.
5. Используй [[04_AI_NOTEBOOKLM_PLAYBOOK]] для глубокого понимания, но не позволяй ИИ заменять твою попытку.
6. Все внешние материалы собраны в [[05_RESOURCE_MAP]] с пояснением, как именно их применять.
7. Для конкретного прохождения урок за уроком используй [[07_LESSON_PACKS]].

## Главная идея

Не учить "инструменты по списку". Строить один сквозной production-like продукт `Retail 360`:

raw sources -> ingestion -> object storage -> warehouse/lakehouse -> dbt marts -> orchestration -> data quality -> streaming -> cloud/IaC -> observability -> data product.

Каждый следующий проект усиливает предыдущий. В финале остается не набор учебных ноутбуков, а портфолио из воспроизводимых репозиториев, архитектурных решений, runbook, тестов, lineage, dashboard и design defense.

## Definition of Done для любой темы

Тема считается усвоенной только если ты можешь:

- объяснить ее за 60 секунд без заметок;
- решить маленькое упражнение без подсказок;
- назвать failure modes и trade-offs;
- применить тему в проекте;
- пройти AI/code review без P0/P1 замечаний;
- ответить на 5 follow-up вопросов;
- повторить через 7-14 дней с retrieval accuracy не ниже 80%.

## Структура vault

- [[00_START_HERE]] - инструкция, порядок, недельный ритм.
- [[01_COURSE_MAP]] - полный 12-18 месячный учебный план.
- [[02_PROJECT_CATALOG]] - проекты, labs, acceptance criteria, portfolio artifacts.
- [[03_REINFORCEMENT_SYSTEM]] - закрепление, Obsidian, spaced repetition, reviews, метрики.
- [[04_AI_NOTEBOOKLM_PLAYBOOK]] - как использовать ChatGPT/NotebookLM для понимания, а не имитации понимания.
- [[05_RESOURCE_MAP]] - существующие ресурсы, курсы, книги, docs, datasets и как встроить их в процесс.
- [[06_WEEKLY_OPERATING_SYSTEM]] - конкретный недельный workflow.
- [[07_LESSON_PACKS]] - конкретные уроки: ссылка на ресурс, упражнение, интерактив, вопросы, project artifact.
- [[08_PROJECT_TEMPLATE]] - структура репозитория `retail-360-data-platform` и шаблоны issue/ADR/README.
- [[09_FORMS_AND_INTERACTIVES]] - готовые формы, сценарии, quiz/interview prompts и интерактивные кейсы.
- `templates/` - шаблоны заметок, labs, ретро, reviews.
