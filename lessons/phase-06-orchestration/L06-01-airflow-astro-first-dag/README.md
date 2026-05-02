---
lesson_code: L06-01
phase: 6
order: 1
title: Airflow Astro CLI — первый DAG
duration_hours: 2
prerequisites: [L03-02]
project: P4
artifacts: [retail360_daily.py, dags/utils.py, .astro/config.yaml]
tags: [airflow, astro, orchestration, dag, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> До Airflow твой pipeline был набором CLI-вызовов в Makefile. С Airflow появляется **time-aware orchestrator**, который знает: что когда должно запуститься, что уже отработало, что повторять при сбое, и кому отправить алерт. Astro CLI убирает 80% pain'а развёртывания и даёт production-like dev-loop за одну команду.

## Outcomes

После урока ты можешь:
1. Развернуть Airflow локально через `astro dev start` (Postgres + scheduler + webserver + triggerer + DAG processor) за 60 секунд.
2. Написать DAG, который запускается ежедневно в 02:00 UTC и выполняет 3 задачи последовательно.
3. Различать `start_date`, `schedule`, `catchup`, `data_interval_start`, `data_interval_end` и не путать их.
4. Использовать `BashOperator` и `PythonOperator` правильно, понимая, когда выбирать каждый.
5. Читать UI: graph view, gantt, logs, retry counts, manual trigger.

## Prerequisites

- [[L03-02-docker-compose-app-postgres-minio|L03-02]] — Docker Compose уже знаешь.
- [[L02-08-cli-typer|L02-08]] — твой CLI `retail360` будет вызываться из Bash-task.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 6, оркестрация.
- `02_PROJECT_CATALOG.md` → P4 (orchestration pipeline).
- `03_REINFORCEMENT_SYSTEM.md` → recall + application карточки.

## Концепт

> [!abstract] Mental model
> DAG = **рецепт** (что и в каком порядке). DagRun = **один приготовленный обед** (конкретный logical_date). Task instance = **одно блюдо** в обеде. Scheduler — повар, который смотрит на часы и запускает рецепты по времени.

### Astro CLI vs vanilla Airflow

| Что | Vanilla Airflow | Astro CLI |
|---|---|---|
| Local dev | docker-compose с 6+ сервисами | `astro dev start` — один файл `Dockerfile` + папка `dags/` |
| Зависимости Python | requirements.txt + image rebuild | `requirements.txt` авто-подхватывается |
| Тесты DAG | сам пишешь pytest fixtures | `astro dev pytest` встроенный |
| Версия Airflow | сам управляешь | `Dockerfile FROM quay.io/astronomer/astro-runtime:11.x.y` |
| Production deploy | DIY (Helm/MWAA/...) | Astronomer Cloud (платно) или MWAA через `astro deploy --mwaa` |

Для обучения и портфолио: **Astro CLI локально + публикация в `retail-360-data-platform/airflow/`** + опциональный MWAA в Phase 09.

### Ключевые понятия времени в Airflow

- `start_date` — самая ранняя дата, для которой DAG может быть запущен. Не "когда я создал DAG", а "с какого logical-времени он логически валиден". Обычно `pendulum.datetime(2024, 1, 1, tz="UTC")`.
- `schedule` — cron-выражение / `@daily` / Dataset / timedelta. Определяет ритм.
- `data_interval_start` / `data_interval_end` — окно данных, которое DAG-Run **обрабатывает**. Для `@daily` запуска `2026-04-28` это `[2026-04-27 00:00, 2026-04-28 00:00)`. **Run происходит в `data_interval_end`, обрабатывает данные предыдущего интервала.**
- `catchup=False` — не запускать пропущенные runs при первом включении. Для обучения **всегда False**, иначе залип в backfill.
- `logical_date` (бывший `execution_date`) — метка интервала, не wall-clock.

### Task Operators — выбор

| Когда | Что выбрать | Пример |
|---|---|---|
| Вызов внешнего CLI | `BashOperator` | `retail360 ingest --date {{ ds }}` |
| Pure Python функция | `@task` (TaskFlow) | разбор JSON, расчёт метрики |
| Запрос в БД | `SQLExecuteQueryOperator` | run SQL hot-fix |
| Файл готов в S3? | `S3KeySensor` | wait for upstream |
| dbt модель | Cosmos `DbtTaskGroup` | см. L06-06 |

## Шаги

1. **Установка Astro CLI**: `brew install astro` (mac) или [официальная инструкция](https://www.astronomer.io/docs/astro/cli/install-cli).
2. **Init проекта**: в `retail-360-data-platform/orchestration/` → `astro dev init`. Появляются: `Dockerfile`, `dags/`, `requirements.txt`, `packages.txt`, `.astro/`.
3. **Поправь `Dockerfile`** под Airflow 2.10+ runtime: `FROM quay.io/astronomer/astro-runtime:11.13.0`.
4. **Создай `dags/retail360_daily.py`** — копируй `templates/retail360_daily.py`.
5. `astro dev start` — поднимется webserver на http://localhost:8080 (admin/admin).
6. В UI: найди DAG `retail360_daily`, включи toggle, кликни "Trigger DAG".
7. Открой Graph view → Gantt → Logs одного task'а — поймай, как читать ошибки.
8. Сломай: измени `BashOperator` команду на `exit 1` → посмотри retry → fix → clear → re-run.

## Interactive scenario

> [!warning] Ситуация
> DAG запланирован `0 2 * * *` (02:00 UTC), `start_date=2024-01-01`. Сегодня 28 апреля 2026. Ты включил DAG в 14:00. Что произойдёт?

> [!success]- Разбор
> Если `catchup=True` — Airflow запустит ~850 backfill runs (с 2024-01-01 до сегодня). Webserver и scheduler могут лечь. Если `catchup=False` — выполнится **только последний запланированный run** (logical_date 2026-04-28 02:00 UTC, который обрабатывает интервал 2026-04-27 → 2026-04-28). Для обучения и почти всех production pipelines — `catchup=False` + явный backfill через CLI.

> [!warning] Ситуация 2
> В `BashOperator` используешь `command="python script.py {{ ds }}"`. DAG-run за `2026-04-28` — что подставится в `{{ ds }}`?

> [!success]- Разбор
> `{{ ds }}` = `data_interval_start` в формате `YYYY-MM-DD`. Для `@daily` run с logical_date 2026-04-28 этот шаблон даст `2026-04-27` (начало интервала). Если нужна дата самого run'а — используй `{{ logical_date | ds }}` или `{{ data_interval_end | ds }}`. **90% людей здесь спотыкается на собеседовании.**

## AI prompts

> [!example] Socratic check
> "Я начинаю с Airflow. Объясни мне разницу между `data_interval_start`, `data_interval_end` и `logical_date` через метафору ресторана (заказ / приготовление / подача). Не приводи код, только понятийную модель."

> [!example] Senior code review
> "Вот мой первый DAG: `[paste]`. Я задал `schedule='@daily'`, `start_date=days_ago(7)`, `catchup=True`. Объясни, какие конкретные операционные риски это создаёт в первый день включения, и почему senior team никогда не пишет `days_ago(...)` в `start_date`."

## Quiz

См. [[quiz|quiz.md]] — 7 вопросов на временные понятия и DAG поведение.

## Anki

См. [[anki|anki.csv]] — 7 карточек, deck `DE::Phase06::Airflow`.

## External repos

См. [[external-repos]].

## Project artifact

```
orchestration/
  Dockerfile
  requirements.txt
  packages.txt
  .astro/config.yaml
  dags/
    retail360_daily.py
    utils.py
```

## Exit criteria

- [ ] `astro dev start` поднимает Airflow за <60s.
- [ ] Твой DAG `retail360_daily` отработал руками минимум 1 раз без ошибок.
- [ ] Можешь объяснить разницу `ds` / `data_interval_end` / `logical_date` без подсказки.
- [ ] Знаешь, почему `catchup=False` — дефолт для обучения.

## Spaced repetition

- D1: повторить временные понятия и Astro CLI команды.
- D7: написать второй DAG (для другого dataset) с `@hourly` и без catchup.
- D30: пересмотреть свой первый DAG — какие refactor'ы видны после L06-04 (idempotency)?
