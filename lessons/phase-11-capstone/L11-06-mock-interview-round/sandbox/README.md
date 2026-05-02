# Sandbox — L11-06

## Goal

Run полный 4-round mock interview day. Identify top-3 weakness areas. Build 2-week remediation plan. Final readiness check before real interviews.

## Files

- `behavioral-prep.md` — 8 STAR stories с story-to-prompt mapping.
- `coding-round-prep.md` — SQL + Python cheat sheet с distributed concepts.
- `mock-interview-script.md` — full day plan, 4 rounds + debrief.
- `feedback-form.md` — score template per round + composite.

## Walkthrough

### Step 1 — Заполни behavioral-prep.md

Write 8 STAR stories. Each ≤ 90 секунд spoken length. Cover categories: conflict, failure, mentorship, technical decision, cross-team, process, ambiguity, disagreement.

**Acceptance:**
- All 8 stories tellable без notes.
- Each R section has measurable number ($, %, time).
- Action sections ≥ 80% "I" pronouns.
- Story-to-prompt mapping filled.

### Step 2 — Заполни coding-round-prep.md

Re-read SQL window function patterns, Python data manipulation, distributed concepts. Не зубри — recall structures.

**Acceptance:**
- Can write top-3 SQL pattern (window/dedup/cohort) from scratch.
- Can write Python dedup + generator + retry decorator.
- Can verbally explain skew, broadcast vs shuffle, idempotency, exactly-once.

### Step 3 — Заполни mock-interview-script.md

Customize day plan:
- Pick mock partner (peer / Pramp / AI).
- Schedule 8-hour block.
- Notify partner of role + script in advance.

**Acceptance:**
- Date locked, partner confirmed.
- All 4 rounds в plan with timeboxes.

### Step 4 — Run mock day

Day-of execution:

**9:00-9:15 Setup:**
```bash
# Tech check
# Recording on (если используешь)
# Notifications off, DND mode
# Coffee, water, paper, pen
```

**9:15-10:15 Round 1 Behavioral:**
- Partner asks 6 prompts из mock-interview-script.md.
- Score each 1-5 на S/T/A/R criteria.
- Fill feedback-form.md Round 1.

**10:45-11:45 Round 2 Coding:**
- 2 SQL + 1 Python problems.
- Verbal narration mandatory.
- Edge case discussion before completion.

**13:00-14:00 Round 3 System design:**
- Run capstone defense (L11-05).
- 30-min defense + 30-min Q&A.
- Score per L11-05 rubric.

**14:30-15:30 Round 4 HM:**
- 5-6 HM probes.
- 5+ reverse questions ready.
- Score per criteria.

### Step 5 — Self-debrief

Open feedback-form.md. Compile scores per round. Calculate weighted composite.

**Acceptance:**
- All round scores filled.
- Composite ≥ 4.0 → ready, < 4.0 → remediation needed.

### Step 6 — 2-week remediation plan

Identify top-3 weakness behaviors. Write specific 14-day plan in feedback-form.md.

**Acceptance:**
- Each weakness has concrete daily actions.
- Mock #2 date scheduled (Day 14).
- Improvement target +0.5 per weakness score.

## AI mock prompts

If running с AI instead of peer:

**Round 1 (Behavioral) — paste this to Claude/GPT-4:**
```
Ты senior hiring manager на FAANG для senior DE position.
Run a 60-minute behavioral round on me.
- Ask 6 questions из standard senior DE behavioral bank.
- After each answer, score 1-5 на STAR criteria (Situation/Task/Action/Result clarity).
- Brutal honest mode: flag every "we" instead of "I", flag missing measurable results.
- After all 6: composite avg + top-2 weaknesses.
Start с question 1.
```

**Round 2 (Coding) — paste:**
```
Ты senior DE interviewer.
Дай мне 2 SQL problems (1 window function, 1 self-join/gaps) + 1 Python data manipulation.
After each problem: score 1-5 на (a) clarification questions, (b) verbal narration, (c) working code, (d) edge cases, (e) optimization.
Я буду думать вслух — challenge me with edge cases.
Start с problem 1.
```

**Round 3 (System design) — paste, attach defense-narrative.md:**
```
Ты senior architect на FAANG.
Defense round 60 min: 30 min для my structured defense, 30 min для your follow-up Q&A.
Use Q&A bank категории: architecture (2), cost (1), security (1), quality (1), reliability (1-2).
Score per L11-05 rubric (clarity, architecture rigor, defense quality, demo-mention, coverage, time).
Brutal mode — find weakest ADR.
```

**Round 4 (HM) — paste:**
```
Ты engineering manager на [Stripe / Datadog / Snowflake — pick].
HM round 45-60 min для senior DE candidate.
Focus: (a) why our team specifically, (b) what they bring, (c) growth direction, (d) red flags.
End с: score 1-5 each criterion + "would I hire" verdict + reasoning.
Start с your first question.
```

## Acceptance

- [ ] 8 STAR stories written + 5/6 prompts auto-matched in <10s.
- [ ] SQL/Python cheat sheet reviewed; top-3 SQL patterns writable from scratch.
- [ ] Mock day completed (4 rounds + debrief).
- [ ] Feedback-form.md filled per round.
- [ ] Composite weighted score calculated.
- [ ] Top-3 weaknesses identified specifically (not "behavioral" but "Round 1 Q3: 'we' 8 times").
- [ ] 2-week remediation plan in feedback-form.md.
- [ ] Mock #2 date scheduled (Day 14).

## Cleanup

- Recording (если есть) → push to Drive, gitignored.
- Feedback-form.md → final fill, push to project repo `docs/capstone/mock-interview-debrief.md`.
- 2-week plan → `docs/capstone/2-week-remediation.md`.

## Final check

After Mock #2 (Day 14), if composite ≥ 4.5/5.0 across both mocks с consistent improvement → **interview-ready**. Submit applications. Apply skill in real loops within 30 days (skills decay otherwise).
