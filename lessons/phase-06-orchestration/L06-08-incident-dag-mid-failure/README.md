---
lesson_code: L06-08
phase: 6
order: 8
title: Incident drill — DAG падает посередине
duration_hours: 2
prerequisites: [L06-04, L06-05]
project: P4
artifacts: [postmortems/dag-mid-failure.md]
tags: [airflow, incident, postmortem, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> На собеседовании spent question: "Расскажи о проде-инциденте — что сломалось, как ты диагностировал, что починил, что изменил после". Без отыгранного incident drill ответ — теоретический. Этот урок симулирует **типичный mid-DAG fail на 17 партиции** и проводит тебя через диагностику, recovery, postmortem.

## Outcomes

После урока ты можешь:
1. Действовать по incident-протоколу: contain → diagnose → mitigate → recover → postmortem.
2. Использовать Airflow CLI и UI для диагностики (logs, gantt, task state, XCom).
3. Восстановить pipeline из failed-состояния без удвоения данных.
4. Написать postmortem без culture-of-blame: timeline, root cause, action items.
5. Превратить инцидент в durable improvement (test, alert, runbook).

## Prerequisites

- [[L06-04-idempotent-retries-xcom|L06-04]] — идемпотентность как защита.
- [[L06-05-backfill-30-days|L06-05]] — backfill для recovery.

## Map к каркасу

- `01_COURSE_MAP.md` → Фаза 6.
- `02_PROJECT_CATALOG.md` → P4, P11.

## Концепт

> [!abstract] Mental model
> Incident — не "ошибка человека", а **симптом плохого system design**. Каждый инцидент — opportunity сделать систему чуть устойчивее. Postmortem без обвинений + конкретные action items = культура надёжности.

### Incident protocol — 5 фаз

1. **Contain** (~5 min): paused upstream/downstream чтобы инцидент не разъехался. Не лечить, не диагностировать. Просто остановить кровотечение.
2. **Diagnose** (~15-30 min): найти **что сломалось** (log, query) и **почему** (root cause). Разделить эти два вопроса. Симптом ≠ причина.
3. **Mitigate** (~30 min): минимальный фикс, который вернёт пользователей в рабочее состояние. **Не** elegant solution. Quick fix, hot patch, rollback.
4. **Recover**: backfill пропущенных партиций, ресет пайплайнов, валидация данных.
5. **Postmortem** (через 1-3 дня): timeline, root cause, action items. Blameless.

### Что искать в Airflow при инциденте

| Где | Что находишь |
|---|---|
| UI → DAG → Graph | Какие task'и failed/skipped/upstream_failed |
| Click task → Logs | Stack trace, последняя успешная операция |
| Click task → Rendered Template | Что **именно** подставилось в `{{ ds }}` (часто здесь скрыт bug) |
| Click task → XCom | Какие значения передались между tasks |
| UI → Browse → DAG Runs | Trend: давно ли ломается, или впервые |
| `airflow tasks states-for-dag-run <dag> <run_id>` | Bird's eye на состояние всех tasks в run'е |
| `airflow dags list-runs -d <dag>` | История runs |
| Astro: `astro dev logs scheduler` | Scheduler-уровневые ошибки (не task logs) |

### Postmortem — структура (без blame)

1. **Summary** — 3 предложения: что произошло, кто пострадал, как починили.
2. **Timeline** — таймштампы UTC: T+0 первый алерт, T+5 contain, T+15 root cause найден...
3. **Root cause analysis** — 5 whys или причинно-следственная диаграмма.
4. **Impact** — кто пострадал, на сколько, finance-cost если применимо.
5. **What went well** — что сработало (мониторинг, runbook, командная коммуникация).
6. **What went wrong** — где не хватило guardrails (только process/code, не люди).
7. **Action items** — конкретные tickets с owner и deadline. Минимум один **prevention** (test/alert), один **detection** (faster fail), один **recovery** (better runbook).

## Шаги

1. Скопируй `templates/buggy_dag.py` в `dags/`.
2. Запусти DAG за `2026-04-28`. Он упадёт на task `transform` (намеренно).
3. **Contain**: pause downstream consumers (если есть).
4. **Diagnose**: открой logs failed task — найди root cause (поделили на 0).
5. **Mitigate**: исправь bug в коде → `astro dev restart` (или просто edit, hot reload).
6. **Recover**: Clear failed task → re-run только его (idempotent task — безопасно).
7. **Validate**: rowcount partition должен совпадать с ожидаемым.
8. Открой `templates/postmortem-template.md` → заполни всеми секциями.

## Interactive scenario

> [!warning] Ситуация
> 03:15 UTC — alert: `retail360_daily.transform_orders` FAILED. Сейчас 03:18. Что первое делаешь?

> [!success]- Разбор
> 1) **Не лезть в код**. Acknowledge alert. 2) Открой DAG в UI. Failed task — `transform_orders`. Проверить, есть ли downstream (`load_to_warehouse`?) — он `upstream_failed`. 3) **Contain**: paused downstream consumer DAGs (BI dashboards), чтобы не показывать stale данные. 4) **Diagnose**: открой logs `transform_orders` → 5 whys. 5) Только теперь решай fix.

> [!warning] Ситуация 2
> Root cause: source-API в этот день вернул 0 rows из-за их maintenance window. Ты сделал `df.amount.mean()` и получил `NaN`. Что в postmortem?

> [!success]- Разбор
> 1) **Detection**: source freshness alert не сработал (`dbt source freshness`). Action: добавить freshness check в DAG как pre-flight. 2) **Prevention**: код не защищался от empty input. Action: assert `len(df) > 0` или return early с warning. 3) **Recovery**: backfill после восстановления API. 4) **Communication**: добавить статус-page для known maintenance windows партнёров.

## AI prompts

> [!example] Postmortem prompt
> "Помоги мне написать postmortem. Инцидент: `retail360_daily.transform_orders` упал в 03:15 UTC, downstream BI 4 часа не обновлялся, 12 stakeholder'ов жаловались. Root cause: source API вернул 0 rows во время их maintenance, наш код не защищался. Дай мне готовую структуру с 7 секциями и 3 action items (1 prevention, 1 detection, 1 recovery). Tone: blameless, focused on system."

## Quiz

См. [[quiz]] — 6 вопросов.

## Anki

См. [[anki|anki.csv]] — 7 карточек.

## External repos

См. [[external-repos]].

## Project artifact

```
docs/
  postmortems/
    2026-04-28-dag-mid-failure.md
  runbooks/
    incident-response.md
```

## Exit criteria

- [ ] Можешь пересказать 5 фаз incident protocol по памяти.
- [ ] Прошёл DAG-mystery от alert'а до postmortem'а.
- [ ] Написал postmortem с 3+ action items без blame.
- [ ] Знаешь, какую страницу UI открывать первой при alert'е.

## Spaced repetition

- D1: повторить 5 фаз protocol.
- D7: симулировать второй инцидент (другой класс ошибок), пройти protocol.
- D30: review своих postmortem'ов — есть ли закрытые action items? Если нет — почему?
