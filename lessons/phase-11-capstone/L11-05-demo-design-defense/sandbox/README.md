# Sandbox — L11-05

## Goal

Записать 10-минутное demo + защитить 30-минутный design defense. Артефакт = recorded video + slides + Q&A bank, ready для отправки на real interview submission.

## Files

- `demo-script.md` — bullet-by-bullet с timestamps для 10-минутного walk.
- `defense-narrative.md` — 30-минутная structure с timing per phase + 5 ADRs walk.
- `qa-prep.md` — 30 типичных challenges + prepared answers.
- `recording-rubric.md` — self-grade rubric с 6 criteria.

## Walkthrough

### Step 1 — Заполни demo-script.md

Адаптируй template под свой capstone. Замени Retail 360 numbers на свои real metrics (если делал project).

**Acceptance:**
- Каждая section имеет explicit timestamp.
- Hook < 30 секунд, на audio (не slide-reading).
- Demo testable end-to-end на clean machine за 10 минут.

### Step 2 — Заполни defense-narrative.md

5 phases × соответствующий timing. Pre-bookmark slides для quick navigation.

**Acceptance:**
- Phase 1 + 2 = 10 минут baseline (set context).
- Phase 3 = 10 минут strict (5 ADRs × 2 минуты).
- Phase 4 = 5 минут (cost + security + GDPR demo).
- Phase 5 = 5 минут Q&A buffer reserved.

### Step 3 — Заполни qa-prep.md

30 questions across 5 categories. Каждый ответ — структура + key numbers.

**Acceptance:**
- ≥30 questions answered.
- Architecture: 10. Cost: 5. Security: 5. Quality: 5. Reliability: 5.
- Numbers explicit: $-amounts, SLO %, MTTD/MTTM/MTTR где applicable.

### Step 4 — Practice schedule

**Week 1:** Write demo script, record raw take, listen, edit script.

**Week 2:** Practice 5 ADRs vocally, 60 sec each, no notes. Record audio-only.

**Week 3:** Full 30-min defense rehearsal с peer or AI interviewer. Use AI prompt:

```
Ты senior architect на FAANG. У тебя 30 минут на design defense моего capstone.
Контекст: [paste defense-narrative.md].
Атакуй каждое решение — найди слабое место в каждом ADR.
Не будь любезен — я хочу realistic prep.
После defense — give 1-5 score per criterion в recording-rubric.md.
```

**Week 4:** Live demo end-to-end на clean machine (Docker container или fresh VM). Recorded final take.

### Step 5 — Self-grade с rubric

После recording, посмотри 1.5x speed. Score per criterion.

**Acceptance:**
- Total ≥ 4.0/5.0.
- No criterion < 3.0.
- Anti-patterns ≤ 2 occurrences.

### Step 6 — Mock interview drill

Schedule 1-2 mock interviews (peer на Pramp или senior DE на interviewing.io).

Compliance officer / CISO challenges (см. L11-04 sandbox README):
- "Покажи как удалишь usr-12345" → walk через Marquez + script.
- "Top-5 threats?" → STRIDE table top-5.

Senior architect challenges:
- "Зачем Iceberg?" → ADR-0010 Context + Decision + Why not Delta.
- "Cost cap $4000 — что если scale 10x?" → revisit triggers + cost canaries.

## Acceptance

- [ ] Demo script с timestamps, 10 минут.
- [ ] Defense narrative с timing, 30 минут.
- [ ] Q&A bank ≥30 prepared answers.
- [ ] Recording rubric self-graded ≥4.0/5.0.
- [ ] Live demo runs end-to-end на чистой машине за <10 минут.
- [ ] Recorded video v1 ready для upload.
- [ ] Mock defense с peer / AI completed (с feedback).
- [ ] Recovery plan если demo упадёт (backup recording / static screenshots).

## Cleanup

Recording files (mp4, webm) — gitignored. Push в Drive / Notion для submission.
Slides — экспорт в PDF, commit в `slides/capstone.pdf`.
