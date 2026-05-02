---
lesson_code: L11-06
phase: 11
order: 6
title: Mock interview round
duration_hours: 2
prerequisites: [L11-05]
project: P13
artifacts:
  - sandbox/templates/mock-interview-script.md
  - sandbox/templates/feedback-form.md
  - sandbox/templates/coding-round-prep.md
  - sandbox/templates/behavioral-prep.md
tags: [capstone, mock-interview, behavioral, coding, system-design]
status: draft
last_reviewed: 2026-04-29
---

> [!info] Зачем этот урок
> Defense (L11-05) — это **system design round**. Реальный senior DE loop = 4 раунда: behavioral, SQL/coding, system design, hiring manager. Без mock-pass через все 4 — выйдешь на real interview с blind spots. Этот урок собирает их в один drill и даёт rubric для self-grade.

## Outcomes
- Запустить полный 4-round mock interview loop (behavioral + SQL/Python + system design + HM).
- Подготовить **STAR-format** ответы на 8-10 типичных behavioral questions.
- Написать coding-prep cheat sheet: SQL window functions, Python data manipulation, distributed concepts.
- Получить **calibrated feedback** от peer / AI interviewer на каждый раунд.
- Identify top-3 weakness areas → plan 2-week remediation.

## Prerequisites
- [[L11-05-demo-design-defense]] — demo + defense ready to run.

## Map к каркасу
- `01_COURSE_MAP.md` → Phase 11 → final capstone milestone.
- `06_WEEKLY_OPERATING_SYSTEM.md` → "interview readiness" gate.

## Концепт

> [!abstract] Mock interview ≠ casual chat. Mock = simulation с feedback.
> Цель не "потренироваться разговаривать", а **measure performance** против rubric и identify gaps. Без structured feedback каждая mock — потерянное время. С rubric и follow-up plan каждая mock сжимает 1-2 недели real prep в один день.

### Анатомия senior DE loop

Real loop FAANG / unicorn / scale-up:

| Round | Length | Focus | Pass bar |
|---|---|---|---|
| Recruiter screen | 30 min | Resume, motivation, salary | "Sounds reasonable" |
| Behavioral / phone | 45-60 min | Past projects, conflicts, leadership | STAR + impact |
| SQL/Python coding | 60 min | 2-3 problems live coding | Working code + edge cases |
| System design | 60 min | Capstone defense (как L11-05) | Trade-offs + rigor |
| Hiring manager (HM) | 45 min | Team fit, growth motivation | Genuine alignment |

**This lesson covers rounds 2-4 and HM**. Recruiter screen — separate prep (negotiation skills).

### Behavioral round patterns

Real prompts (50-question bank — see `behavioral-prep.md`):
- "Tell me about a time you had a conflict с product manager."
- "Describe a project that failed. What did you learn?"
- "How do you decide between two technical approaches?"
- "Tell me about a time when you had to push back on leadership."
- "Walk me through how you mentor junior engineers."

**STAR format = mandatory:**
- **S**ituation: 1 sentence, set context (team, role, timeline).
- **T**ask: 1 sentence, specific responsibility.
- **A**ction: 3-5 sentences, *what YOU did* (not "we"). Specific decisions.
- **R**esult: 1-2 sentences, measurable impact (number, %, $) + lesson learned.

Anti-patterns:
- ❌ "We" — interviewer doesn't know YOUR contribution.
- ❌ Vague results ("it went well", "team was happier").
- ❌ "Honestly, I can't think of a time..." — failure of prep, not of experience.
- ❌ Telling 3-minute story when 90 seconds enough.

### SQL/Python coding round

Typical problems (2-3 in 60 min):

**SQL (always present):**
- Window function: nth event per user, running totals, ranking.
- Self-join: gaps and islands, sessionization.
- Group + filter: top-N per category, cohort retention.

**Python (often):**
- Data manipulation: dict aggregation, generator чтения large file.
- API client: pagination, retry, idempotency.
- Algorithmic: rare for DE (sometimes lite — list dedup, hashmap counting).

**Distributed concepts (verbal):**
- Skew handling, broadcast vs shuffle joins.
- Idempotent batch design.
- Backpressure в streaming.

**Coding round rubric** (за код, не speed):
1. **Communicates intent before typing** (clarifies inputs, edge cases).
2. **Working code on first attempt** for happy path.
3. **Tests verbally** ("если NULL? если duplicate?").
4. **Optimization mentioned** (when relevant).

### Hiring manager (HM) round

Different focus — НЕ technical depth. HM checks:
- **Why this team** (not "any DE job"). Specific to company's data problems.
- **Growth motivation** — what role progression you want.
- **Team fit signals** — how you collaborate, give/receive feedback.
- **Red flags** — bad-mouthing past employer, unrealistic compensation, vague answers.

**Questions you should ask HM:**
- "What does success look like for this role at 6 months?"
- "What's the team's biggest current technical debt?"
- "How does the team make architecture decisions — РFC? consensus? lead-driven?"

### 4-round mock workflow

Day-of execution:

| Time | Round | Self-prep | Feedback type |
|---|---|---|---|
| 9:00-10:00 | Behavioral | 8 STAR stories ready | Peer asks 6, scores 1-5 |
| 11:00-12:00 | SQL/Python | Cheat sheet reviewed | Peer/AI watches code, scores |
| 13:00-14:00 | System design | Demo + defense (L11-05) | Senior peer or AI |
| 14:30-15:30 | HM round | Company research done | Peer plays HM, gives "would I hire?" |
| 16:00-17:00 | Debrief | All notes compiled | Self-grade + plan |

**Total day**: 8 hours. Tighter than real loop (4 hours), but deliberately compressed to drill all 4 in one day.

### Calibration with AI

Если live peer недоступен — AI works (с правильным prompting):

```
Ты hiring manager на senior DE position в [company-type].
Веди behavioral round 30 минут — задавай вопросы из своего bank.
После каждого моего ответа give 1-5 score per STAR format + 1 sentence specific feedback.
Final: weak/medium/strong overall.
```

Calibration tip: ask AI для **brutal honest** mode. Default AI кокетничает.

### Common feedback patterns

After 50+ mock interviews observed:

**Behavioral failures:**
- 60% — "we" instead of "I" (no clear contribution).
- 25% — no measurable result.
- 15% — story too long without focus.

**Coding failures:**
- 40% — jumps to coding без clarification.
- 30% — no edge case discussion (NULL, empty, duplicate).
- 20% — silent typing (interviewer can't follow thinking).
- 10% — gives up too easily on stuck moments.

**System design failures:**
- 50% — no constraint-driven decisions (treats NFRs как "nice to have").
- 30% — implementation details over trade-offs.
- 20% — can't articulate "why not Snowflake" beyond cost.

**HM failures:**
- 70% — "I want to learn X" instead of "I bring Y to your team".
- 30% — can't articulate why THIS company specifically.

### 2-week remediation plan

После mock day, identify top-3 weakness и run targeted drill:

**If weakness = behavioral:**
- Day 1-3: Re-write 8 STAR stories with measurable results.
- Day 4-7: Record yourself telling each story, target 90 секунд.
- Day 8-10: 2 new mock behavioral rounds.

**If weakness = coding:**
- Day 1-5: Solve 5 SQL window function problems on Stratascratch.
- Day 6-10: Solve 5 Python data manipulation на LeetCode (easy/medium tagged "hash table").
- Day 11-14: 2 timed coding mocks.

**If weakness = system design:**
- Re-watch your defense recording.
- Read 3 system design write-ups (Uber, Netflix, Spotify data platforms).
- Re-do L11-02 ADR practice with one new ADR (e.g., "data quality framework: dbt vs GE vs Soda").

## Шаги
1. Заполни `behavioral-prep.md` — 8 STAR stories.
2. Заполни `coding-round-prep.md` — SQL + Python cheat sheets.
3. Заполни `mock-interview-script.md` — план 4-round day.
4. Run mock day (peer or AI).
5. Заполни `feedback-form.md` — grades + comments per round.
6. Identify top-3 weaknesses → write 2-week remediation plan.

## Interactive scenario

> [!warning] Mock interviewer: "Расскажи о случае, когда ты сильно ошибся в production."
> Ты paniked: "ну, у меня было... я не помню..."

> [!success]- Разбор
> Это самая частая behavioral failure. Подготовка = mandatory. Сделай так:
>
> **STAR template (90s):**
> - **S:** "В прошлой компании я был DE owner на pipeline для marketing analytics."
> - **T:** "Релиз нового SCD2 model on production без backfill validation."
> - **A:** "В результате 3 дня dashboard показывал stale customer segments. Я обнаружил это сам, но через 16 часов после деплоя. Сразу alerted leadership, написал postmortem, добавил pre-deploy data diff check в CI."
> - **R:** "Бизнес impact $2k overspend на email кампании на wrong segment. Lesson: data diff in CI становится default для всех SCD2 changes — saved 2 похожих incidents в next 6 мес."
>
> Если такого опыта НЕТ — возьми pet project failure (например, capstone postmortem из L10-06). Interviewer не разлИчает strict prod vs serious side project, главное — measurable impact + reflection.

## AI prompts

> [!example] Brutal behavioral interviewer
> "Ты senior hiring manager на FAANG. У меня 30 минут behavioral round. Задавай 6 questions из своего bank, по 5 минут каждый. После каждого ответа give 1-5 score per STAR criterion (Situation/Task/Action/Result clarity). НЕ будь любезен — find every "we" instead of "I"."

> [!example] SQL coding interviewer
> "Ты senior DE interviewer. Дай мне 2 SQL problems — 1 window function, 1 self-join. Я буду думать вслух, ты следуй: (a) clarification questions noted, (b) edge cases noted, (c) optimal complexity discussed. Score 1-5 после."

> [!example] HM round simulator
> "Ты engineering manager в [Stripe / Datadog / Snowflake]. У тебя 30 минут с senior DE candidate. Focus на: (a) why our team specifically, (b) what they bring, (c) growth direction, (d) red flags. End с 'would I hire?' verdict + reasoning."

## Quiz
[[quiz]]

## Anki
[[anki]] — deck `DE::Phase11::MockInterview`.

## External repos
[[external-repos]]

## Project artifact

В `retail-360-data-platform`:
- `docs/capstone/mock-interview-debrief.md` — full feedback compilation.
- `docs/capstone/2-week-remediation.md` — targeted weakness plan.

## Exit criteria
- [ ] 8 STAR stories written + rehearsed (90s each).
- [ ] SQL/Python cheat sheet completed.
- [ ] Full mock day completed (4 rounds in 1 day).
- [ ] Feedback form filled per round (1-5 score + comments).
- [ ] Top-3 weaknesses identified.
- [ ] 2-week remediation plan written.
- [ ] Self-confidence: "если завтра real interview — pass-shot ≥ 50%".

## Spaced repetition
- **D1:** Re-read top-2 weakest STAR stories vocally. 90 секунд.
- **D7:** Replay full coding round (SQL + Python), self-time ≤ 60 минут.
- **D14:** Second mock day с different peer / AI. Compare scores to D0.
- **D30:** Third mock + identify drift. Real interview ready.
