# Behavioral Prep — 8 STAR Stories

> Pre-write 8 stories that cover common categories. Real interviewer asks 5-7 in 45-60 min round. Re-use stories — same story can answer multiple prompts (e.g., "biggest mistake" + "what did you learn from failure").

## Story bank

### Story 1: Conflict с product / leadership

**Prompt examples:** "Tell me about a conflict с PM", "Time you pushed back on leadership", "Disagreement on technical approach".

> [!example] Template
> **S (15s):** "Last quarter at [company], я был tech lead на customer analytics initiative."
> **T (10s):** "PM хотел shipping dashboard за 2 недели на raw data; я знал data quality issues нужно resolve first."
> **A (60s):** "Я предложил compromise: ship MVP за 3 недели с 3 critical DQ checks. Я подготовил 1-pager с 3 quality scenarios что могут break public dashboard. Provided cost estimate ($2k engineering effort). Walked PM through risk vs reward. PM agreed на 3 weeks. Я coordinated с DQ team на schema contracts, wrote singular tests на dbt, set up alerting Tier P1."
> **R (15s):** "Dashboard shipped 3 weeks. 0 reported data quality incidents в first 6 months. PM later cited этот как 'best collaboration с data team'. Lesson: bringing trade-off с numbers > arguing principles."

**Categories covered:** conflict, prioritization, communication, leadership.

---

### Story 2: Production failure / incident

**Prompt examples:** "Tell me о time you broke production", "Biggest mistake", "Incident response".

> [!example] Template
> **S (15s):** "В прошлой роли я owned daily marketing analytics pipeline."
> **T (10s):** "Released SCD2 model для customer segments без proper backfill validation."
> **A (60s):** "Я обнаружил 16 hours после deploy что dashboard showed stale segments. Immediately Slack-noted leadership, paused dependent campaigns, ran data diff between expected vs actual. Found schema change в upstream Salesforce broke incremental logic. Wrote runbook fix, deployed within 4 hours. Wrote blameless postmortem, identified missing pre-deploy data diff check. Added it to CI, плюс scheduled quarterly DQ contract review."
> **R (15s):** "Initial impact: $2k overspend на email кампании на wrong segment. Long-term: data diff в CI prevented 2 similar incidents в next 6 months. Lesson: post-mortem-driven prevention worth 10x reactive fixing."

**Categories covered:** failure, ownership, learning from mistakes, postmortem culture.

---

### Story 3: Mentorship / growing others

**Prompt examples:** "Time mentoring junior", "How you grow team", "Helping struggling colleague".

> [!example] Template
> **S:** "Я onboarded new junior DE на dbt project 4 months ago."
> **T:** "Junior был struggling с incremental models — kept rerunning full refresh."
> **A:** "Я didn't fix code for them. Instead, set up 30-min weekly pairing для 4 weeks. Walked through one incremental model concept per session: unique_key, filter logic, idempotency. Gave them 1 small задачу after each session. Reviewed their PRs с specific 'why this works' comments, not 'fix this'."
> **R:** "After 4 weeks, junior shipped first incremental model independently. After 3 months, they led migration of 5 legacy models to incremental. Lesson: teaching > doing for long-term team velocity."

**Categories covered:** mentorship, leadership, communication, patience.

---

### Story 4: Technical decision / trade-off

**Prompt examples:** "Tough technical decision", "Choosing between options", "Trade-off you owned".

> [!example] Template
> **S:** "On capstone Retail 360, нужно было выбрать query engine — Athena vs Snowflake."
> **T:** "Cost cap $4000/мес NFR-3. Both options technically viable."
> **A:** "Я wrote ADR-0011 с 4 options: Athena, Snowflake, Trino self-host, Databricks SQL. Prototyped 3 sample queries on Athena (real data 10GB) — measured cost ($0.05) and latency (8s P95). Snowflake equivalent estimated $5k+/мес. I documented trade-offs: Athena cheaper but limited to S3-format data; Snowflake full-features but vendor lock + cost overrun. Defended ADR с stakeholders на 30-min meeting."
> **R:** "Athena chosen. Real cost over 3 months: $850/мес (within $1k allocated). $0.0079/order unit economic — 60% cheaper than Snowflake estimate. Lesson: prototype real workload before architecture commitment; don't trust vendor pricing pages."

**Categories covered:** technical depth, decision-making, ADR culture, cost ownership.

---

### Story 5: Cross-team collaboration

**Prompt examples:** "Worked across teams", "Stakeholder management", "Communication across functions".

> [!example] Template
> **S:** "Built lineage instrumentation (OpenLineage) для data platform."
> **T:** "Required adoption from 4 teams: ML, Marketing, Finance Analytics, Compliance."
> **A:** "Я didn't mandate. Instead, ran 4 30-min team-specific demos showing concrete value: ML team — 'feature engineering debugger'; Marketing — 'campaign attribution chain'; Finance — 'revenue calc audit'; Compliance — 'GDPR impact analysis'. Adopted Marquez UI + per-team dashboards. Created Slack #data-lineage support channel."
> **R:** "All 4 teams onboarded в 2 months. ML team self-reported 50% reduction в feature debugging time. Compliance used lineage в 2 actual GDPR investigations. Lesson: adoption = function of perceived value × demo concreteness, not policy."

**Categories covered:** stakeholders, communication, adoption, influence-without-authority.

---

### Story 6: Process improvement

**Prompt examples:** "Improved a process", "Efficiency win", "Initiative you led".

> [!example] Template
> **S:** "On-call rotation для DE team had 8-12 alerts per shift, 70% false positives."
> **T:** "Alert fatigue был visible — engineers ignoring legit issues."
> **A:** "Я analyzed 3 weeks of alerts, classified by severity (P0-P3) and false-positive rate. Proposed routing tiers: P0 → PagerDuty oncall, P1 → PagerDuty business hours only, P2 → Slack, P3 → daily digest. Updated Alertmanager config. Wrote false-positive postmortem template, mandated FP review for any alert > 25% FP rate. Trained team на template."
> **R:** "Alert volume dropped from 8-12 to 2-3 per shift. P0 false positives dropped to <5%. Engineers reported on-call shift quality 'noticeably better'. Lesson: оperational pain points solvable с structure + measurement, not с 'more alerts good' instinct."

**Categories covered:** process, on-call, oбservability, analytics-driven improvement.

---

### Story 7: Ambiguity / unclear requirements

**Prompt examples:** "Working with unclear ask", "Defining your own goals", "Ambiguous problem".

> [!example] Template
> **S:** "Leadership wanted 'better data quality' но no specifics."
> **T:** "Translate vague mandate into concrete plan."
> **A:** "Я started with stakeholder interviews — 5 people across exec/PM/analyst. Identified 3 actual pain points: stale dashboards, silent failures in pipelines, unclear ownership. Proposed quality framework: SLOs per dataset, severity tiers, owner registry в schema.yml. Wrote 2-page proposal с phased rollout (Q1 SLOs, Q2 alerting, Q3 ownership). Got buy-in from 3 of 4 stakeholders."
> **R:** "Q1 shipped: 12 P0/P1 datasets had SLO definitions. Q2: alerting tiers cut MTTM by 40%. Lesson: ambiguous mandates require disambiguation work *before* execution work — interview stakeholders first."

**Categories covered:** ambiguity, planning, stakeholder management, execution.

---

### Story 8: Disagreement с senior / peer

**Prompt examples:** "Disagreed с tech lead", "Time you were proven wrong", "Heated debate".

> [!example] Template
> **S:** "Senior architect proposed Delta Lake; я proposed Iceberg для capstone."
> **T:** "Genuinely conflicted technical decision на $$ project."
> **A:** "Я didn't argue principles. Instead I prototyped both on real workload (Athena + Spark cross-engine read). Documented results: Iceberg V2 worked across engines с MERGE; Delta read-only via Athena (no MERGE). Brought results to architecture review. Architect и I разобрали data — they updated their position. ADR-0010 was joint write-up."
> **R:** "Iceberg chosen. 3 months production: 0 cross-engine read issues. Architect and я now collaborate weekly. Lesson: technical disagreement resolves с data, not с rank. Prototyping > arguing."

**Categories covered:** disagreement, evidence-based, collaboration, intellectual humility.

---

## Story-to-prompt mapping

| Prompt category | Best stories |
|---|---|
| Conflict | 1, 8 |
| Failure / mistake | 2 |
| Mentorship | 3 |
| Technical decision | 4, 8 |
| Cross-team / stakeholders | 5, 7 |
| Process / efficiency | 6 |
| Ambiguity | 7 |
| Disagreement | 8, 1 |
| Leadership | 1, 3, 6 |
| Communication | 1, 3, 5 |

## Practice schedule

- **Day 1-3:** Write all 8 stories. Aim 90 секунд each spoken length.
- **Day 4-7:** Record yourself telling each story. Listen back. Cut filler.
- **Day 8-10:** Mock с peer/AI — 6 random prompts из story-to-prompt mapping.
- **Day 11-14:** Identify 2 stories that consistently scored lowest. Rewrite + re-record.

## Anti-patterns checklist

After рecording, listen для:
- ❌ "We" в Action section. Count occurrences. Goal: ≤ 20% of action verbs.
- ❌ R section without numbers ($, %, time, count).
- ❌ Story duration > 2 minutes без interrupt-friendly pause points.
- ❌ "Honestly..." / "to be fair..." / "I guess..." — softening hedges.
- ❌ "Actually" used > 2x per story.
- ❌ Negative framing of past employer ("they were dysfunctional").

## Pass criteria

- All 8 stories tell-able без notes в 90s ± 15s.
- Each story has measurable R (number).
- Action section ≥ 80% "I" pronouns.
- 5/6 mock prompts answered с appropriate story matched in <10s.
