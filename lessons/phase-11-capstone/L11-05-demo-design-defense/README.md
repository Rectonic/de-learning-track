---
lesson_code: L11-05
phase: 11
order: 5
title: 10-min demo и 30-min design defense
duration_hours: 3
prerequisites: [L11-01, L11-02, L11-03, L11-04]
project: P13
artifacts:
  - sandbox/templates/demo-script.md
  - sandbox/templates/defense-narrative.md
  - sandbox/templates/qa-prep.md
  - sandbox/templates/recording-rubric.md
tags: [capstone, demo, defense, presentation, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> На рынке у DE-кандидата есть 40 минут чтобы показать что он знает свою архитектуру: 10 минут demo + 30 минут design defense. Этот урок — практика obsessively repeatable narrative, которым ты пройдёшь на любом senior interview.

## Outcomes
- Записать 10-минутное demo: live walk через работающий pipeline (от ingest до dashboard) с озвучкой.
- Написать 30-минутный defense narrative с заранее выученными ответами на 10 типичных challenges.
- Подготовить Q&A bank: 30+ вопросов, которые могут спросить на defense.
- Сформировать **3-5 confident statements** про каждое решение в стеке (вместо "не знаю").
- Различать **chasing detail** (плохо) и **calibrated confidence** (хорошо) на сложных вопросах.

## Prerequisites
- [[L11-01-requirements-architecture-matrix]] — requirements + architecture готовы.
- [[L11-02-adr-practice]] — 5 ADRs написаны.
- [[L11-03-cost-defense-aws]] — cost model заполнен.
- [[L11-04-security-governance-review]] — security artifacts готовы.

## Map к каркасу
- `01_COURSE_MAP.md` → Phase 11 → "Communicating architecture".
- Финальный capstone artifact: пресентация ready для live recording.

## Концепт

> [!abstract] Defense ≠ documentation. Defense = repeatable narrative.
> Хорошая system design сессия — не "я расскажу что я делал", а **structured story** с обозначенным началом-серединой-концом, плотностью 1-3 секунд на слайд, и подготовленными ответами на topical follow-ups. Нерпактикуемая защита всегда хуже скриптованной.

### Demo structure (10 минут)

**0:00–0:30 — Hook**
- "Я строю Retail 360, аналитика на 5 источников, $2300/мес, 99.5% freshness SLO. Покажу live: от webhook до Looker dashboard."
- Не вступление "меня зовут", не "я учился 18 месяцев".

**0:30–2:30 — End-to-end данные путь**
- Запусти Stripe webhook simulator → событие падает в Kafka → Spark Streaming → Iceberg silver → dbt mart → Looker refresh.
- Показывай Marquez UI прыгая по lineage = "вот это пришло сюда".

**2:30–5:00 — Quality + observability**
- Открой dbt docs / GE checkpoint / freshness alert dashboard.
- "Сейчас сломаю" → запусти inject_failure.py → freshness alert приходит в Slack → triage в Marquez.

**5:00–7:00 — One ADR walk**
- Выбери самое неординарное решение (Iceberg или Athena), объясни trade-off.
- Покажи C4 L2 диаграмму как опору.

**7:00–9:00 — Cost & security highlights**
- 30 секунд: $2300/мес, $0.005/order, 60% дешевле Snowflake.
- 30 секунд: GDPR demo (real или recorded).
- 30 секунд: STRIDE top-3.

**9:00–10:00 — Wrap + invitation**
- "Вот что готов defend. Что хотите глубже?"
- Don't summarize — invite questions.

### Design defense structure (30 минут)

**Phase 1 — Problem framing (5 мин)**
- Recap requirements (F/NFR/C from L11-01).
- Constraints как driver of decisions.

**Phase 2 — Architecture overview (5 мин)**
- C4 L1 → L2 walk.
- Key data flows.

**Phase 3 — 5 ADRs walk (10 мин по 2 минуты каждый)**
- ADR-0010 Iceberg, 0011 Athena, 0012 EMR, 0013 Spark Streaming, 0014 Orchestration.
- Per ADR: Context (30s) → Decision (15s) → Why not alternatives (45s) → Trigger (30s).

**Phase 4 — Cost & security (5 мин)**
- Top-3 cost components + unit economics.
- Top-3 threats + mitigations.
- GDPR demo (если remaining).

**Phase 5 — Q&A (5 мин)**
- Reserved buffer для interviewer questions.
- Have prepared "если спросят X — скажи Y".

### Calibrated confidence

Когда interviewer спрашивает "что-то ты не знаешь":
- ❌ "Не знаю" (плохо без context).
- ❌ "Думаю что..." (vague guess).
- ❌ Тянуть из памяти конкретный API call который не помнишь.
- ✅ "Не уверен в детали X. Подход к investigation: Y. Если неправильно — quickly recover".

Пример: "Не помню точный синтаксис Athena partition projection. Подход: docs lookup за 2 мин или test query на small dataset. В моём ADR-0011 это work-as-designed feature, не critical detail в production".

### Q&A bank — 30 типичных challenges

См. `qa-prep.md` для прорабатанных ответов. Категории:

**Architecture (10 вопросов)**:
1. Зачем Iceberg а не Delta?
2. Почему Athena а не Snowflake?
3. Как выглядит CDC из Postgres?
4. Что в bronze, silver, gold?
5. Почему dbt а не direct SQL?
6. Idempotency — где вы её applied?
7. Schema evolution — как handle?
8. Что в backfill 90 дней?
9. Lineage — вы emit или receive?
10. Lakehouse vs warehouse vs data lake?

**Cost (5)**:
11. Почему $2300?
12. Top-3 cost drivers?
13. Где можно срезать $500?
14. Snowflake equivalent?
15. Cost canaries?

**Security (5)**:
16. STRIDE — top threat?
17. PII — как identify?
18. GDPR erasure timeline?
19. CI runner compromise?
20. Public bucket leak — defenses?

**Quality (5)**:
21. Тесты на каком слое?
22. Freshness vs volume — что важнее?
23. Alert fatigue — как избежать?
24. Postmortem — у вас была?
25. SLO — error budget?

**Reliability (5)**:
26. Single-AZ vs multi-AZ?
27. Backfill RTO?
28. Что если MWAA упал?
29. Stream lag — как track?
30. Disaster recovery?

### Recording rubric

Если защита асинхронная (recorded video):

| Criterion | Weight | Scoring |
|---|---|---|
| Clarity (нет filler "ээ", четкая структура) | 20% | 1-5 |
| Architecture rigor (trade-offs justified) | 25% | 1-5 |
| Defense quality (no hand-waving on hard Qs) | 20% | 1-5 |
| Live demo works | 15% | 1-5 |
| Cost / security / quality coverage | 15% | 1-5 |
| Time discipline (within window) | 5% | 1-5 |

### Practice schedule

- **Week 1**: write demo script. Record + listen. Edit.
- **Week 2**: practice 5 ADRs defense per-day, 60 sec each.
- **Week 3**: full 30-min defense rehearsal with peer / AI interviewer.
- **Week 4**: live demo end-to-end на clean machine (no muscle memory shortcuts).

## Шаги
1. Заполни `demo-script.md` — bullet за bullet, с timestamps.
2. Запиши raw video 10-min demo, посмотри в воспроизведении, ловишь места где провалился.
3. Заполни `defense-narrative.md` — 30-минутная structure с timing.
4. Заполни `qa-prep.md` — ответы на 30 challenges.
5. Mock defense с AI или peer (см. AI prompts).
6. Final recording — sharable artifact.

## Interactive scenario

> [!warning] Interviewer: "Через 5 минут начинается defense. Вы готовы?"
> Анализируем что должно быть на руках.

> [!success]- Разбор
> 1. **Live system**: working demo на clean machine — `make demo` запускает synthetic events, ровно работает 10 минут.
> 2. **Slides**: 12-15 slides на 30 минут — C4 диаграммы, 1 slide per ADR, cost breakdown table, top threats.
> 3. **Talking points memorized**: Hook (30s), 5 ADRs (по 2 мин), cost summary (1 мин), security summary (1 мин). Можешь повторить с закрытыми глазами.
> 4. **Q&A bank**: 30 ответов проработаны, не из памяти, но с muscle.
> 5. **Recovery script**: если live demo упал — backup recording / static screenshots.
> 6. **Calm**: full sleep night before, water bottle, no last-minute changes.
> Если что-то из этого нет — defense будет improv, hit-or-miss.

## AI prompts

> [!example] Brutal mock interviewer
> "Ты senior architect на FAANG. У тебя 30 минут на design defense моего capstone. Атакуй каждое решение — найди слабое место в каждом ADR. Не будь любезен, я хочу realistic prep."

> [!example] Demo script doctor
> "Вот мой demo script на 10 минут. Прочитай и выкини: 1) filler words, 2) повторяющиеся слова, 3) unjustified claims. Должно быть hookful от 0:00 до 0:30."

> [!example] Q&A coverage check
> "Я подготовил 30 типичных вопросов. Идентифицируй какие категории я под-covered (мало вопросов) и какие могут быть на real interview которые я missed."

## Quiz
[[quiz]]

## Anki
[[anki]] — deck `DE::Phase11::Defense`.

## External repos
[[external-repos]]

## Project artifact
В `retail-360-data-platform`:
- `docs/capstone/demo-script.md`
- `docs/capstone/defense-narrative.md`
- `docs/capstone/qa-prep.md`
- `recordings/demo-v1.mp4` + `defense-v1.mp4` (gitignored, в Drive).
- `slides/capstone.pdf` или Excalidraw с slide flow.

## Exit criteria
- [ ] Demo script with timestamps, 10 минут.
- [ ] Defense narrative with timing, 30 минут.
- [ ] Q&A bank ≥30 prepared answers.
- [ ] Live demo runs end-to-end на чистой машине.
- [ ] Recorded video v1 + reviewed по rubric.
- [ ] Mock defense с peer / AI completed.
- [ ] Recovery plan если demo upadёт.

## Spaced repetition
- **D1:** repeat 5 ADRs vocally 60 sec each, no notes.
- **D7:** full demo run на новой машине (или fresh terminal).
- **D30:** review recording, identify drift / improvements.
