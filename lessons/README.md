# Lessons — атомарные уроки поверх каркаса

> [!info] Что это
> 99 уроков по 11 фазам, каждый — самостоятельная папка с теорией, готовым docker-окружением, кодом-стартером, эталоном, формой квиза, Anki-карточками и (для концептуальных тем) Excalidraw-диаграммой.

## Как пользоваться

1. Открой [[00_LESSON_INDEX]] — там Dataview-таблицы по фазам, проектам, статусу и продолжительности.
2. Возьми ближайший урок по своему уровню (см. колонку `status` и `prerequisites`).
3. В папке урока: сначала `README.md` (теория + шаги), затем `sandbox/` (`make up` запускает окружение), затем `quiz.md`, потом импортируй `anki.csv` в Anki.
4. После урока обнови `status: completed` и `last_reviewed` во frontmatter — Dataview сразу подсветит, что готово.

## Связь с каркасом

| Каркасный документ | Что он даёт уроку |
|---|---|
| [[01_COURSE_MAP]] | В какую фазу входит урок (поле `phase`). |
| [[02_PROJECT_CATALOG]] | Какой проект P0–P13 он питает (поле `project`). |
| [[03_REINFORCEMENT_SYSTEM]] | Как обращаться с Anki, типы карточек, skill heatmap. |
| [[04_AI_NOTEBOOKLM_PLAYBOOK]] | Промпты для секции AI prompts. |
| [[05_RESOURCE_MAP]] | Глобальный каталог. Урок ссылается на конкретные подразделы. |
| [[06_WEEKLY_OPERATING_SYSTEM]] | Как раскладывать уроки по неделе. |
| [[07_LESSON_PACKS]] | Light-index фаз. Дублирует ссылки на `lessons/`. |

## Структура папки урока

```
L05-03-incremental-models/
  README.md                  # Главный файл, открывай первым
  quiz.md                    # 8–12 вопросов через callout
  anki.csv                   # 5–12 карточек, формат TSV
  excalidraw.excalidraw.md   # (опционально)
  external-repos.md          # 3–5 репо именно по теме
  sandbox/
    README.md
    Makefile                 # up / seed / run / test / down / clean
    docker-compose.yml
    starter/                 # код с TODO
    solution/                # эталон
    tests/
  assets/
```

## Принципы

- **AWS-only** для облака. Локально — LocalStack + MinIO + DuckDB как замены.
- **Только бесплатное.** Все ссылки в `external-repos.md` и `05_RESOURCE_MAP` — open-source / free-tier.
- **Sandbox запускается одной командой** на чистом ноутбуке без AWS-аккаунта.
- **Один сквозной домен — Retail 360.** Все семплы данных, fact/dim, события и метрики живут в этом домене (см. [[_shared/sample-data-generators/README]]).

## Куда смотреть, если впервые

- Совсем с нуля — [[phase-00-foundation/L00-01-git-as-engineering-tool/README]].
- Уже знаком с git/python — [[phase-01-sql-modeling/L01-01-cte-readability/README]].
- Хочется быстро увидеть готовый pipeline — [[phase-05-dbt/L05-01-dbt-init-sources-staging-ref/README]] (потребует пройти Phase 00).
