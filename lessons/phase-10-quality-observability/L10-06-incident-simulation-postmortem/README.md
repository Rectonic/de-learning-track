---
lesson_code: L10-06
phase: 10
order: 6
title: Incident simulation + postmortem
duration_hours: 2
prerequisites: [L10-01, L10-05, L06-08]
project: P11
artifacts:
  - sandbox/templates/null-spike-postmortem.md
  - sandbox/templates/inject_failure.py
  - sandbox/templates/timeline_template.md
  - sandbox/templates/runbook-template.md
tags: [incident, postmortem, blameless, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> До сих пор ты тренировался **строить**. Этот урок — про то, что бывает когда оно ломается. Senior DE — это не "тот, кто не ломает", а "тот, кто умеет восстановить и научить других не повторять". Postmortem — главный инструмент превращения инцидента в системные изменения. Без него один и тот же баг прилетает 4 раза в год, разные люди тратят те же часы, lessons-not-learned.

## Outcomes
- Инжектировать контролируемую поломку в локальный pipeline (NULL spike) и зафиксировать timeline.
- Написать blameless postmortem по шаблону (Summary, Timeline, RCA, Impact, Action items).
- Различать **5 Whys** vs **fishbone** vs **Pareto** для root cause analysis.
- Написать runbook, который позволит на‑call инженеру починить инцидент **без тебя**.
- Отличать симптом-фикс от RCA-фикса; формулировать action items, а не "be careful next time".

## Prerequisites
- [[L10-01-quality-dimensions-severity]] — severity matrix известен.
- [[L10-05-freshness-volume-alerts]] — алерты настроены, видим первое уведомление.
- [[L06-08-incident-dag-mid-failure]] — был тренинг с Airflow-инцидентом.

## Map к каркасу
- `01_COURSE_MAP.md` → Phase 10 → "Incident response and learning loop".
- `02_PROJECT_CATALOG.md` → P11 → `postmortems/` директория.
- `03_REINFORCEMENT_SYSTEM.md` → failure-mode cards (anti-patterns в RCA).

## Концепт

> [!abstract] Postmortem ≠ "что мы сделали не так"
> Postmortem — это **rebuild конструктивный**: timeline (как именно развалилось), root cause (почему именно так), impact (что задело и кого), action items (что **системно** меняем, чтобы класс ошибок исчез). Главное правило — **blameless**: фокус на системе, не на людях. Не "Иван запушил баг", а "не было pre-merge теста, ловящего этот класс ошибок".

### Anti-patterns в RCA

| Анти-паттерн | Пример | Что делать |
|---|---|---|
| Симптом-фикс | "добавил try/except и продолжил pipeline" | Найди почему туда вообще попадал NULL — фикс источника |
| One-Why | "потому что Иван запушил баг" | Спроси ещё 4 раза "почему" |
| Generic action item | "нужно быть внимательнее на ревью" | "Добавить sql-fluff правило L047 в pre-commit" |
| Action item без owner | "кто-то напишет тест" | "Аня закрывает к 2026-05-12, тикет JIRA-XXX" |
| Постмортем для P0 only | "это всего лишь P2" | Любой инцидент с >30 мин time-loss заслуживает разбора |

### 5 Whys на конкретном примере

> Symptom: NULL spike в `email` колонке `dim_customers`, BI отчёт по retention сломан.
>
> 1. **Почему NULL?** Source CDC поток отдал event с `email=null`.
> 2. **Почему source отдал null?** Schema в Salesforce поменяли — поле стало `optional`.
> 3. **Почему мы не заметили?** dbt тест `not_null` стоит на staging-таблице, а не на bronze (где удар первым).
> 4. **Почему тест на staging?** Когда писали проект, бронзовый слой был "trust source". С тех пор source поменялся, доверие неуместно.
> 5. **Почему не пересмотрели доверие?** Не было ритуала ревью contracts с upstream.
>
> RCA: отсутствие schema contract review process с Salesforce-командой.
> Action items:
> 1. Добавить `not_null email` тест на bronze слой (быстрый фикс).
> 2. Установить квартальный sync с Salesforce-DE на schema changes (системный фикс).
> 3. Документировать data contract как ADR (превентивный фикс).

### Структура postmortem (Google SRE-style)

```
1. Summary (3–5 строк)
   Что случилось, когда, на сколько, кого задело.

2. Impact
   - Метрики: rows affected, customers affected, revenue impact, user-facing time
   - Severity: P0/P1/P2/P3 (по [[L10-01-quality-dimensions-severity]])

3. Timeline (UTC, по минутам)
   - Detection: как поняли (alert/user report/manual)
   - Response: что делали в каком порядке
   - Mitigation: когда симптом ушёл
   - Resolution: когда rootcause закрыт

4. Root Cause Analysis
   - 5 Whys или другая методика
   - Что именно сломалось технически (контрибьютор + триггер)

5. What went well
   - Какие сигналы сработали как ожидалось
   - Что в процессе помогло

6. What went poorly
   - Какие алерты опоздали или вообще не сработали
   - Где терялось время

7. Lessons Learned
   - 2–3 главных вывода

8. Action items (с owner, deadline, ticket)
   - Quick wins (<1 неделя)
   - Systemic (<1 квартал)

9. Supporting evidence
   - Графики, скриншоты, логи, links на dashboards
```

### Detection — Mitigation — Resolution

Три точки на timeline, считаются метрики MTTR:
- **MTTD** (time to detect): инцидент начался — мы узнали.
- **MTTM** (time to mitigate): мы узнали — симптом ушёл (часто != fix).
- **MTTR** (time to resolve): полностью починено + tests добавлены.

Improvement priority: MTTD > MTTM > MTTR. Самый дорогой — те минуты, когда бизнес страдает, а DE не знает.

### Blameless culture

Без неё постмортемы превращаются в трибунал, инженеры скрывают инциденты, repeat-frequency растёт. Правила:
1. **People do their best** with available information.
2. **Process > person**: спрашиваем "что в процессе позволило?"
3. **Action items не наказание**: не "Ваня будет писать только тесты месяц".
4. **Read-only audience**: на разборе нет менеджеров — иначе нет honesty.

### Runbooks — pair с postmortem

Runbook = "что делать когда X горит". Постмортем рождает runbook:
```
# Runbook: NULL spike in dim_customers.email

Trigger: alert "freshness P1 + dq P1 dim_customers"
Owner: data-platform team

## Quick check (2 min)
1. Open Marquez → dim_customers → last successful run.
2. Run query: SELECT COUNT(*), COUNT(email) FROM dim_customers WHERE day = today;
3. If null_pct > 10%: continue. Else: false alarm, document.

## Mitigation (5 min)
1. dbt run --select +dim_customers --vars 'fail_on_null_email: false'
   (temporarily relax to unblock downstream)
2. Notify #data-incidents что mart_customer работает с stale data.

## Investigation (30 min)
1. ...
```

## Шаги
1. **Inject failure**: `inject_failure.py` записывает 30% NULL в `email` колонку bronze CSV. Pipeline продолжает работать, тест на bronze не было.
2. **Wait for alerts**: `freshness_check.py` (см. [[L10-05-freshness-volume-alerts]]) триггерит. Если volume не упал — лучше: добавить `expect_column_values_to_not_be_null` на email.
3. **Triage**: создать `incidents/INC-2026-04-28-null-spike/` с timeline-черновиком в realtime.
4. **Mitigate**: dbt fix (e.g., `coalesce(email, 'unknown')`) и redeploy mart.
5. **RCA**: 5 Whys, найти отсутствующий тест.
6. **Postmortem**: заполнить шаблон, провести 30-минутный blameless разбор (даже если ты один — пройти по шаблону голосом).
7. **Action items**: тикет на bronze-тест, тикет на data contract review, runbook в `docs/runbooks/`.

## Interactive scenario

> [!warning] Pager в 03:14
> 03:14 PagerDuty: "P1 freshness mart_revenue_daily". Ты на on-call. У тебя:
> - Marquez: `mart_revenue_daily` last successful run в 02:30, текущий в 03:00 — FAILED.
> - dbt run log: ошибка "column email cannot be null in dim_customers" но в `dim_customers` нет такого constraint.
> - Slack: #data-incidents тихо.
>
> Что делаешь в первые 15 минут?

> [!success]- Разбор
> **Минута 0–2: Acknowledge + сообщить**
> - PagerDuty ack (стопает дальнейшее эскалирование).
> - Slack `#data-incidents`: "P1 mart_revenue_daily failed at 03:00, investigating" — даже если все спят, бизнес-команда увидит утром.
>
> **Минута 2–5: Triage**
> - Открыть Marquez, найти upstream `dim_customers` last run — успешен в 03:05.
> - SELECT COUNT(*), COUNT(email) FROM dim_customers — вижу 25% NULL email.
> - Вспомнить: ошибка `column email cannot be null` — значит downstream (mart_revenue) считает email обязательным, и оно начинает падать на NULL.
>
> **Минута 5–10: Mitigate**
> - Самый быстрый: `dbt run --select mart_revenue_daily --vars 'allow_null_email: true'` (если был флажок). Если нет — quick PR с `coalesce(email, 'unknown@unknown.com')`, merge без ревью с пометкой "incident", запустить рукой.
> - Уведомить downstream BI: данные ушли с workaround, mark provisional.
>
> **Минута 10–15: Document**
> - Открыть `incidents/INC-2026-04-28-null-mart-revenue/timeline.md` начать live-журнал (минуты, действия).
> - Не углубляться в RCA сейчас — это завтра.
> - Если чувствуешь что zone выходит за P1 — escalate до P0 (зови второго oncall).
>
> **Анти-паттерн**: не лезть сразу в Salesforce-source разбираться "почему email пустые". Mitigate first, RCA later — иначе бизнес страдает дольше.

## AI prompts

> [!example] Generate timeline from logs
> "Вот сырые Airflow + dbt логи за 2:30–4:00 UTC. Построй таблицу-timeline в формате `time | action | actor | outcome`. Идентифицируй detection point, mitigation point, resolution point."

> [!example] 5-Whys facilitation
> "Я объясню симптом. Задавай вопрос 'почему' пять раз, после каждого моего ответа. На пятом — суммируй системный фикс. Симптом: [описание]."

> [!example] Action items review
> "Вот список AI из моего постмортема. Для каждого скажи: это quick-win (<1 нед) или systemic (>1 кв)? Кто owner логически? Какой тикет (e.g., JIRA-style description)?"

## Quiz
[[quiz]]

## Anki
[[anki]] — deck `DE::Phase10::IncidentResponse`.

## External repos
[[external-repos]]

## Project artifact
В `retail-360-data-platform`:
- `postmortems/INC-2026-04-28-null-spike.md` — заполненный шаблон.
- `docs/runbooks/dim-customers-null-spike.md` — runbook вышел из постмортема.
- `dbt/models/bronze/_bronze_tests.yml` — `not_null email` добавлен на bronze.
- `docs/contracts/salesforce-customers.md` — data contract задокументирован.

## Exit criteria
- [ ] Incident инжектирован контролируемо в sandbox.
- [ ] Alert получен (или explicit gap идентифицирован "не было алерта на это").
- [ ] Timeline зафиксирован минута-в-минуту.
- [ ] Postmortem заполнен по полному шаблону (все 9 секций).
- [ ] 5 Whys приводит к не-симптому, а к системной причине.
- [ ] Action items имеют owner + deadline + ticket reference.
- [ ] Runbook написан и сохранён в `docs/runbooks/`.

## Spaced repetition
- **D1:** прочитай чужой постмортем (см. external-repos: gitlab.com/gitlab-com/gl-infra/production) и идентифицируй 5 Whys в нём.
- **D7:** инжектируй второй failure (volume drop) и пройди весь loop без подсказок.
- **D30:** делай review накопленных AI: какие закрыты, какие protrahated — почему.
