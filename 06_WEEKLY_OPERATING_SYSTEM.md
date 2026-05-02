# Weekly Operating System

Это операционная система обучения: как каждую неделю превращать ресурсы в skill.

## Weekly planning, 30 минут

Заполни:

```text
Week:
Phase:
Main skill:
Project increment:
Primary resource:
Official reference:
Practice drills:
Review target:
Definition of done:
```

Пример:

```text
Week: 31
Phase: dbt
Main skill: incremental models
Project increment: events_incremental mart
Primary resource: dbt Learn + dbt incremental docs
Official reference: docs.getdbt.com incremental models
Practice drills: duplicate events, late events, full refresh
Review target: AI checks idempotency and full-refresh strategy
Definition of done: dbt build passes, duplicates prevented, ADR written
```

## Weekly rhythm

### Session A: Learn and reproduce

60-90 минут:

1. Read/watch one small resource section.
2. Reproduce the simplest example.
3. Write a concept note.
4. Create 2-3 retrieval cards.

### Session B: Drill

60-90 минут:

1. Closed-book attempt.
2. Solve small lab.
3. Break it intentionally.
4. Fix it.
5. Record bug/root cause/prevention.

### Session C: Project build

2-3 часа:

1. Add one project increment.
2. Write or update tests/checks.
3. Update README/ADR.
4. Run full local verification.

### Session D: Review and reinforce

60-90 минут:

1. AI code/design review.
2. NotebookLM grounded review if sources exist.
3. Mock interview 10-20 minutes.
4. Weekly retro.
5. Select next week's gaps.

## Weekly deliverables

Minimum:

- 1 project increment;
- 1 lab note;
- 1 concept note;
- 5 retrieval cards;
- 1 review note;
- 1 retro.

Strong week:

- 2-3 labs;
- 1 incident/debugging drill;
- 1 architecture decision record;
- 1 before/after performance or quality improvement;
- 1 mock interview.

## Monthly review

Every 4 weeks:

1. Demo current project.
2. Run all tests/checks.
3. Do system design walkthrough.
4. Update skill heatmap.
5. Archive resolved gaps.
6. Choose next month capstone increment.

## Quarter review

Every 12 weeks:

1. Incident simulation.
2. Portfolio cleanup.
3. External-style mock interview.
4. Rewrite top-level README.
5. Record 5-10 minute demo.

## Red flags

Stop and adjust if:

- you have 20+ saved links and no runnable code;
- you cannot explain last week's topic without notes;
- your project only runs manually;
- you skip tests because "it's just learning";
- AI gives answers before you attempt;
- every week starts a new project instead of improving the same system.

