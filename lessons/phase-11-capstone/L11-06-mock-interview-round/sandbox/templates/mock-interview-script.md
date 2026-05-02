# Mock Interview Script — Full 4-Round Day

> Compress real loop (4 hours real-time + travel) в один deliberate practice day. Run with peer or AI. Goal: 4 rounds + debrief in 8 hours.

**Date planned:** ____________
**Mock partner:** _____________ (peer / AI)
**Recording:** [yes / no]

---

## Day plan

| Time | Round | Duration | Focus |
|---|---|---|---|
| 9:00-9:15 | Setup + warmup | 15 min | Tech check, noise check |
| 9:15-10:15 | Round 1: Behavioral | 60 min | 6 prompts из bank |
| 10:15-10:45 | Break + notes | 30 min | Self-assess |
| 10:45-11:45 | Round 2: SQL/Python coding | 60 min | 2 SQL + 1 Python |
| 11:45-13:00 | Lunch + warmup defense | 75 min | Re-read defense-narrative |
| 13:00-14:00 | Round 3: System design | 60 min | Capstone defense (L11-05) |
| 14:00-14:30 | Break | 30 min | Tea, stretch |
| 14:30-15:30 | Round 4: Hiring manager | 60 min | Why-this-team round |
| 15:30-16:30 | Self-debrief | 60 min | Fill feedback-form.md |
| 16:30-17:00 | Plan remediation | 30 min | Top-3 weaknesses → 2-week plan |

---

## Round 1: Behavioral (60 min)

### Setup (5 min)

> [Interviewer to candidate]
> "I'd like to understand your past projects and how you collaborate. I'll ask 6 behavioral questions. After each, I'll briefly score using STAR criteria. We have 60 minutes total — about 8-10 minutes per question including discussion. Sound good?"

### 6 prompts to ask (interviewer picks any 6)

1. "Tell me about a time you disagreed с a senior on a technical decision. How did it resolve?"
2. "Describe a project where you made a significant mistake. What did you learn?"
3. "Walk me through a complex technical decision you owned end-to-end."
4. "Tell me about a time you had to work с a difficult stakeholder."
5. "Describe a process improvement you initiated. What was the impact?"
6. "Time you mentored someone less experienced."
7. "How do you handle ambiguous requirements?"
8. "Tell me о a production incident you was involved in."
9. "Describe a time you advocated for a tooling/architecture change."
10. "Walk through your approach to giving difficult feedback."

### Scoring (interviewer fills `feedback-form.md`)

Per response, score 1-5:
- **S — Situation clarity:** Set context within 15-20 секунд?
- **T — Task ownership:** Made clear what THEY personally owned?
- **A — Action specificity:** "I" not "we"? Specific decisions?
- **R — Result measurability:** Numbers, %, $? Lesson articulated?

Aggregate: average across questions, weighted equal.

---

## Round 2: SQL/Python coding (60 min)

### Setup (5 min)

> "Two SQL problems и one Python. Live coding. Think out loud. Я не expect perfect syntax — I want to see how you reason. Use any environment you're comfortable с."

### Problem 1: SQL window function (15 min)

**Setup:**
> "Table `events(user_id, event_type, event_at)`. Find users whose 3rd event was 'purchase'. Return distinct user_ids."

**Expected approach:**
```sql
SELECT user_id
FROM (
  SELECT
    user_id,
    event_type,
    ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY event_at) AS rn
  FROM events
) ordered
WHERE rn = 3 AND event_type = 'purchase';
```

**Edge cases interviewer probes:**
- "Что если ties (same event_at)?" → tie-break with secondary column.
- "Что если user has < 3 events?" → not in result, correct.
- "Performance на 1B rows?" → partition + index discussion.

### Problem 2: SQL self-join / gaps (20 min)

**Setup:**
> "Table `logins(user_id, login_date)`. Find longest consecutive login streak per user."

**Expected approach:** gaps and islands с (login_date - row_number) trick.

### Problem 3: Python data manipulation (20 min)

**Setup:**
> "Given list of order dicts с possible duplicates by `order_id`. Keep latest version (by `updated_at`). Return list."

**Expected approach:**
```python
def dedup_keep_latest(orders: list[dict]) -> list[dict]:
    latest = {}
    for order in orders:
        oid = order['order_id']
        if oid not in latest or order['updated_at'] > latest[oid]['updated_at']:
            latest[oid] = order
    return list(latest.values())
```

**Edge cases probed:**
- "Что если updated_at missing?" → KeyError vs default.
- "Memory efficiency для 100M orders?" → can't fit in memory; use generator + sorted external merge.

### Scoring criteria

Per problem, 1-5:
- **Clarification:** asked good Qs before coding?
- **Verbal narration:** thought out loud?
- **Working code:** correct on happy path?
- **Edge cases:** surfaced before completion?
- **Optimization:** mentioned where relevant?

---

## Round 3: System design (60 min)

This is your **capstone defense from L11-05**. Run as designed:

- Phase 1: Problem framing (5 min)
- Phase 2: Architecture overview (5 min)
- Phase 3: 5 ADRs walk (10 min)
- Phase 4: Cost & security (5 min)
- Phase 5: Q&A buffer (5 min)

Total 30 min defense + 30 min interviewer follow-up Q&A.

### Interviewer follow-up questions (pick 5-7)

Use Q&A bank из L11-05 (qa-prep.md). Skew toward:
- 2 architecture (Iceberg, Athena rationale)
- 1 cost (where can cut $500?)
- 1 security (top STRIDE threat)
- 1 quality (alert fatigue)
- 1-2 reliability (DR scenario, RTO drill)

### Scoring use L11-05 recording rubric

Same 6 criteria, same weights. Plus follow-up Q score 1-5 per question.

---

## Round 4: Hiring manager (60 min)

### Setup (5 min)

> "I'm engineering manager на the team you'd join. We have ~45 minutes. I want to learn о you, your interests, your questions для me."

### HM probes (interviewer asks 5-6)

1. "Walk me through your recent project — what excited you most?"
2. "Why this team specifically? What's our current data problem you're drawn to?"
3. "Describe your ideal manager. What kind of feedback works for you?"
4. "Where do you see yourself technically в 2-3 years?"
5. "How do you handle pushback on technical decisions from non-technical leadership?"
6. "When was the last time you changed your mind о a strong technical opinion?"
7. "What's a tool/practice your past team had that you'd want to bring here?"
8. "Salary expectations?" (HM may probe — be ready)

### Reverse questions (candidate to HM)

After HM finishes, 5-10 minutes for **your** questions. Have ≥5 prepared. Examples:
- "What does success look like for this role at 6 months / 1 year?"
- "What's the biggest technical debt the team currently lives with?"
- "How does the team make architecture decisions — RFC, consensus, lead-driven?"
- "What's one thing you'd change about the team's culture if you could?"
- "How does the team measure data quality currently?"
- "What's the on-call expectation for this role?"

### Scoring

HM fills 1-5:
- **Why-this-team specificity:** generic ("cool data problems") or specific ("your real-time fraud feature store")?
- **Bring vs grow ratio:** 80/20 ideal?
- **Reverse questions quality:** generic ("what's the culture") or substantive ("how decisions made")?
- **Red flags:** salary unrealistic? bad-mouth past employer? entitled tone?
- **Genuine fit signal:** would I hire? (1 = no, 5 = enthusiastic yes)

---

## Self-debrief (60 min after rounds)

Open `feedback-form.md`. Compile per-round scores. Total weighted:
- Behavioral: 25%
- Coding: 25%
- System design: 30%
- HM: 20%

Threshold:
- ≥ 4.0/5.0 weighted → ready для real interview.
- 3.5-4.0 → 2 weeks targeted prep then re-mock.
- < 3.5 → 4 weeks prep + reconsider timing.

---

## Remediation plan (30 min)

Identify **top 3 weakest items** (not rounds — specific behaviors). Examples:
- "Round 1 Q3: said 'we' 8 times in Action — must rewrite Story 4."
- "Round 2 Problem 2: 4 minutes silent stuck — practice gaps-and-islands pattern."
- "Round 4: blanked on 'why this team' — need 3 specific reasons before next interview."

Write 2-week plan:
- Week 1 (Days 1-7): deliberate practice on each weakness.
- Week 2 (Days 8-14): mock #2 same format. Compare scores.

Save to `docs/capstone/2-week-remediation.md` в project repo.
