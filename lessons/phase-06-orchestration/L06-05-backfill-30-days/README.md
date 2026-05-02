---
lesson_code: L06-05
phase: 6
order: 5
title: Backfill 30 дней с recovery
duration_hours: 2
prerequisites: [L06-04]
project: P4
artifacts: [quarterly-backfill.md, backfill-orders-runbook.md]
tags: [airflow, backfill, runbook, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> "Источник переехал на новую схему — нам нужно перезалить последние 30 дней. Pipeline начнёт сегодня в 03:00, расскажи план". Это типичный понедельник DE. Без чёткого backfill-протокола это становится 8-часовым crunch'ом с двумя инцидентами и одной потерянной партицией.

## Outcomes

После урока ты можешь:
1. Использовать `airflow dags backfill` CLI с правильным окном (`-s start -e end`).
2. Использовать `Mark Failed → Clear` для перезапуска прошлых run'ов через UI.
3. Контролировать throttling: `max_active_runs`, `pool`, `concurrency`.
4. Написать backfill runbook (план, шаги, validation, rollback) до запуска, не во время.
5. Различать idempotent backfill (можно гонять) vs destructive backfill (нужны snapshot'ы).

## Prerequisites

- [[L06-04-idempotent-retries-xcom|L06-04]] — идемпотентность task'а.
- [[L04-06-backfill-window-idempotent-overwrite|L04-06]] — overwrite на storage уровне.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 6.
- `02_PROJECT_CATALOG.md` → P4.

## Концепт

> [!abstract] Mental model
> Backfill = N исторических DAG-runs за заданное окно дат. Каждый run обрабатывает свой `data_interval`. Если task'и идемпотентные → backfill безопасен. Если нет — backfill УДВАИВАЕТ или ЗАМУСОРИВАЕТ данные.

### Три способа backfill'а

| Способ | Когда | Команда |
|---|---|---|
| `airflow dags backfill` CLI | Большое окно, много дат, контролируемый прогресс | `airflow dags backfill retail360_daily -s 2026-04-01 -e 2026-04-30` |
| UI → Clear past runs | 1-3 даты, ad-hoc | UI → Browse → DAG Runs → select → Clear |
| Trigger DAG with logical_date | Точечно одна дата | UI → Trigger w/ Config → выставить `logical_date` |

CLI = главный путь для production backfill.

### Throttling — критично!

```bash
# плохо: 30 параллельных runs убьют downstream API
airflow dags backfill retail360_daily -s 2026-04-01 -e 2026-04-30

# хорошо: ограничиваем параллелизм
# 1) на уровне DAG: max_active_runs=2 в @dag()
# 2) на уровне CLI: --reset-dagruns --rerun-failed-tasks
```

Дополнительно используй **pools** для shared resources:

```python
fetch_task = BashOperator(..., pool="api_partner", pool_slots=1)
# В UI → Admin → Pools → создай api_partner со slots=3
```

Тогда вне зависимости от того, сколько DAG-runs параллельно, к API партнёра идёт максимум 3 одновременных запроса.

### Backfill runbook — обязательные секции

1. **Trigger** — почему нужен backfill (incident/schema change/source restate).
2. **Window** — exact `start_date`/`end_date` с timezone.
3. **Pre-flight checks** — текущее состояние данных (rowcount, distinct keys), бэкап snapshot если destructive.
4. **Steps** — конкретные команды по порядку.
5. **Validation** — SQL queries чтобы убедиться "данные совпадают с источником".
6. **Rollback** — как откатить если в середине что-то пошло не так.
7. **Resume** — что делать если процесс упал на 17 дне из 30.

Этот runbook пишется **до** backfill'а, не после.

### Destructive vs Idempotent backfill

- **Idempotent**: каждый task переписывает partition атомарно (`delete_matching`). Backfill — просто гоняй runs, всё восстановится.
- **Destructive**: SCD2 snapshots, append-only audit logs, materialized views с deduplication по first-seen. Здесь backfill **может потерять историю**. Перед: snapshot БД, rollback план, согласование с stakeholder'ами.

## Шаги

1. Открой DAG `idempotent_orders` из L06-04.
2. **Pre-flight**: посчитай текущие rowcounts за `2026-04-01..2026-04-30` (в нашем случае пусто — sandbox).
3. Запусти backfill:
   ```bash
   astro dev bash
   airflow dags backfill idempotent_orders \
     --start-date 2026-04-01 \
     --end-date 2026-04-30 \
     --reset-dagruns
   ```
4. В UI → Browse → DAG Runs увидишь 30 новых runs.
5. Validation: посчитай rowcount per partition — должно быть 100/день.
6. Re-run backfill той же командой — count'ы НЕ должны удвоиться.
7. Открой `templates/backfill-orders-runbook.md` и заполни своими цифрами.

## Interactive scenario

> [!warning] Ситуация
> Backfill за 30 дней. На 17-й партиции упал с `ConnectionError: API timeout`. CLI остановился. Что делаешь?

> [!success]- Разбор
> 1) Не паниковать — у нас idempotent task, ничего не сломалось. 2) `airflow dags backfill ... --start-date 2026-04-17 --end-date 2026-04-30 --reset-dagruns` — продолжить с 17. 3) Альтернатива: `--rerun-failed-tasks` если нужно только failed re-run'ить. 4) Записать в runbook: "API нестабильный → добавить deferrable timeout 30min к sensor'у на API readiness".

> [!warning] Ситуация 2
> Stakeholder просит "перезалить с января по март". 90 дней × несколько источников. Каждый run = 5 минут.

> [!success]- Разбор
> 90 × 5 = 450 минут = 7.5 часов. Plus возможные retries. Пробить:
> - throttling: `max_active_runs=2..4` чтобы не убить API.
> - окна: разбить на 4 batch'а по 22 дня, каждый — отдельный backfill, между ними validation.
> - communication: уведомить downstream consumers, freeze release window.
> - monitor: рядом терминал с `watch airflow dags state` чтобы видеть прогресс.

## AI prompts

> [!example] Runbook draft prompt
> "Я делаю backfill orders pipeline за 2026-04-01..2026-04-30. Источник изменил schema — теперь поле `currency` всегда USD. Помоги мне написать runbook: 7 секций (trigger/window/preflight/steps/validation/rollback/resume), c конкретными bash-командами и SQL-валидациями. Не пиши код, только структуру и проверки."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 6 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
docs/
  runbooks/
    backfill-orders.md     # шаблон runbook'а
    quarterly-backfill.md  # реальный примерный pre-mortem
```

## Exit criteria

- [ ] Можешь написать backfill runbook за 30 минут.
- [ ] Знаешь что `--reset-dagruns` делает и когда его использовать.
- [ ] Различаешь idempotent vs destructive backfill.
- [ ] Использовал pools хотя бы раз для throttling.

## Spaced repetition

- D1: повторить таблицу способов backfill'а.
- D7: написать pre-mortem для гипотетического "перезалить весь Q1".
- D30: review своих runbook'ов — что добавил из реального опыта?
