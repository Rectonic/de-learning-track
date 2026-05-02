# Recording Rubric — Self-Grade

> После recording, посмотри своё видео в воспроизведении на 1.5x speed. Grade каждый criterion 1-5. Целевой total ≥ 4.0/5.0 для submission-ready.

---

## Scoring

| Criterion | Weight | Score (1-5) | Notes |
|---|---|---|---|
| Clarity (нет filler "ээ", четкая структура) | 20% | _ | |
| Architecture rigor (trade-offs justified) | 25% | _ | |
| Defense quality (no hand-waving on hard Qs) | 20% | _ | |
| Live demo works (no errors, predictable timing) | 15% | _ | |
| Cost / security / quality coverage | 15% | _ | |
| Time discipline (within window ±2 min) | 5% | _ | |
| **Weighted total** | **100%** | _ | _/5.0 |

---

## Criterion details

### 1. Clarity (20%)

**5 — Excellent:**
- No filler words ("um", "ээ", "you know") more than 1-2 per minute.
- Each section opens with explicit signpost ("Now I'll cover X").
- Sentences complete — no trail-offs.
- Vocabulary precise — distinguishes "incremental" vs "merge", "lakehouse" vs "warehouse".

**3 — Acceptable:**
- Some fillers (3-5/min). Listener follows but with effort.
- Section transitions occasional fuzzy.

**1 — Failing:**
- Filler dominates. Listener struggles to extract structure.
- Run-on sentences. No clear sectioning.

### 2. Architecture rigor (25%)

**5 — Excellent:**
- Each ADR cites Context + Decision + ≥3 rejected alternatives с reasons + numeric trigger to revisit + verification metrics.
- Trade-offs explicit: "Я выбрал X over Y because (cost/operational/team-skills/lock-in)".
- Constraints (NFRs) drive decisions, not personal preference.

**3 — Acceptable:**
- ADRs present with Context + Decision но alternatives shallow.
- Trade-offs implicit, not explicit.

**1 — Failing:**
- "Это просто стандартное решение" без justification.
- Alternatives missed or hand-waved ("Snowflake — too expensive").
- No trigger to revisit.

### 3. Defense quality (20%)

**5 — Excellent:**
- Hard questions met с calibrated confidence ("Не помню детали X. Подход: Y. Не critical в production.").
- Pushback handled gracefully — agrees если valid, defends если evidence-based.
- Visible meta-cognition: "Good question, let me think..." (acceptable 1-2x).

**3 — Acceptable:**
- Most questions answered confidently. 1-2 instances of hand-waving.
- Some halu under pressure.

**1 — Failing:**
- "Не знаю" without recovery strategy.
- Halucinated API names / commands confidently stated.
- Long silences (>5s) under pressure.

### 4. Live demo works (15%)

**5 — Excellent:**
- All commands run without errors. Timing predictable (within 10s of plan).
- Recovery plan visible — backup recording referenced if anything fails.
- Screen properly sized — terminal text legible.

**3 — Acceptable:**
- 1-2 minor hiccups (typo, slow Spark startup) — но recovers.
- Demo finishes within window.

**1 — Failing:**
- Critical command fails — demo breaks down.
- No recovery plan visible.
- Spends >2 minutes troubleshooting on camera.

### 5. Cost / security / quality coverage (15%)

**5 — Excellent:**
- Cost: $-amount + unit economic + top-3 drivers + guardrails.
- Security: top-5 STRIDE threats per-component + GDPR runbook + classification.
- Quality: SLO/SLA distinction + alerting tiers + postmortem example.

**3 — Acceptable:**
- All three covered но some shallow (e.g., security only mentions BPA).

**1 — Failing:**
- One of three skipped or superficial ("у нас есть IAM").
- No numbers (no $, no SLO %, no MTTD).

### 6. Time discipline (5%)

**5 — Excellent:**
- Demo: 9:30-10:30 (target 10:00).
- Defense: 28-32 minutes (target 30:00).
- Q&A buffer fully reserved.

**3 — Acceptable:**
- Within ±3 minutes of target.

**1 — Failing:**
- Demo > 12 min или < 8 min.
- Defense > 35 min или < 25 min.

---

## Self-review process

1. **First pass:** watch full recording 1.5x speed, no pause. Note overall feel.
2. **Second pass:** pause at every section transition, score 1-5 per criterion.
3. **Third pass:** identify top-3 improvements для next take.
4. **Decide:** if total ≥ 4.0 — submit. If < 4.0 — schedule re-record.

## Common improvements log

After each take, record observations here:

### Take 1 (2026-04-22)

- Score: 3.4/5.0.
- **Improvements:** Cut Phase 1d to 60s (was 120s). Add explicit signposts. Practice ADR-0011 — fumbled Snowflake cost.

### Take 2 (2026-04-25)

- Score: 3.9/5.0.
- **Improvements:** Camera angle better. Reduced fillers from 5/min to 2/min. Demo rehearse on clean machine.

### Take 3 (2026-04-28)

- Score: 4.3/5.0. **Submission-ready.**
- **Notes:** Could improve: GDPR demo timing was rushed (45s budget, took 30s — felt skipped). For interview, allocate 60s.

---

## Anti-patterns to flag

Watch your recording for these. Each = -0.5 from total.

- ❌ "Я ещё не разбирался с..." (passive defeat).
- ❌ Reading slides word-for-word.
- ❌ Apologizing ("sorry for the delay", "this is messy").
- ❌ Self-deprecation ("I'm not sure if this is right").
- ❌ Filler "type of" / "kind of" (vague hedging).
- ❌ "obviously" / "trivially" (over-confident, alienates interviewer).
- ❌ Looking down/away from camera for >5s consecutive.

## Pass criteria для interview submission

- Total score ≥ 4.0/5.0.
- No criterion < 3.0.
- No anti-pattern occurrences > 2.
- Time within ±2 min of target.
- Recording quality (audio + video) acceptable for upload.
