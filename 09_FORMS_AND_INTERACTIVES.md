# Forms and Interactive Materials

Эти формы нужны для закрепления. Их можно перенести в Google Forms, Typeform, Obsidian templates, Notion database или GitHub issue templates.

## Lesson completion form

```text
Lesson:
Date:
Time spent:

Primary resource used:
Exact section/page/video:

Before learning:
What did I think I already knew?
Confidence 0-100:

After learning:
Explain the concept in 5 sentences:

Hands-on evidence:
Command/code/query:
Output:
Test/check:

Failure case:
What did I break intentionally?
What happened?
How did I detect it?
How did I fix it?

Retrieval:
3 questions I can answer without notes:
1.
2.
3.

Gap:
What still feels shaky?
Smallest next drill:
```

## Weekly review form

```text
Week:
Module:

Shipped:
- Project artifact:
- Tests/checks:
- Docs:

Resources actually used:
1.
2.

Retrieval score:
Correct first try:
Failed:

Review findings:
P0:
P1:
P2:
P3:

Most important gap:
Evidence:
Next drill:

Next week:
One project increment:
One concept:
One debugging drill:
```

## SQL interactive scenarios

### Scenario SQL-1: Revenue doubled

Prompt:

```text
Daily revenue doubled after adding order_items to the mart.
Tables: orders, order_items, payments.
Your task:
1. Write 3 diagnostic SQL queries.
2. Identify likely grain mismatch.
3. Propose corrected mart design.
4. Add a test preventing recurrence.
```

Expected checks:

- count rows before/after join;
- count distinct order_id;
- compare payment amount vs item amount;
- document mart grain.

Questions:

1. Which table defines revenue grain?
2. Which join can multiply rows?
3. What test would catch this?
4. What metric definition should change?
5. How would this show up in BI?

### Scenario SQL-2: Retention disagreement

Prompt:

```text
Product reports 38% monthly retention, Finance reports 31%.
Investigate using customers, orders, refunds, payments.
```

Expected actions:

- define active customer;
- handle refunded orders;
- define month boundary/time zone;
- compare cohort definitions.

## Python ingestion interactive scenarios

### Scenario PY-1: Partial API failure

Prompt:

```text
The API returned pages 1, 2, 4, 5. Page 3 timed out.
Raw files for pages 1 and 2 are already written.
Design recovery behavior and implement a test.
```

Questions:

1. Should partial raw writes be committed?
2. How does manifest status change?
3. What is retryable?
4. What test proves rerun safety?
5. What should logs include?

### Scenario PY-2: Schema drift

Prompt:

```text
Source added column discount_code and removed column coupon_id.
Downstream dbt model fails.
Classify change and propose handling.
```

Expected output:

- schema diff;
- compatibility decision;
- downstream impact list;
- migration note.

## dbt interactive scenarios

### Scenario DBT-1: Failing relationship test

Prompt:

```text
dbt relationship test fails:
fct_orders.customer_id has values missing from dim_customers.
Decide whether to block publish.
```

Questions:

1. Is the dimension late or is fact invalid?
2. What severity is this?
3. Should unknown customer row exist?
4. What source owner should be contacted?
5. What test or model change prevents recurrence?

### Scenario DBT-2: Incremental duplicate

Prompt:

```text
Incremental model appends duplicate rows after rerun.
Find likely cause and define fix.
```

Expected actions:

- inspect unique key;
- inspect incremental filter;
- run full refresh in dev;
- add duplicate test.

## Orchestration interactive scenarios

### Scenario ORCH-1: Retry creates duplicates

Prompt:

```text
Airflow task failed after inserting 80% of rows.
Retry inserted all rows again.
Design idempotent task behavior.
```

Questions:

1. Should task write to temp table first?
2. Should publish be atomic?
3. What is the natural key?
4. What cleanup happens before retry?
5. What does runbook tell operator?

### Scenario ORCH-2: Backfill changed history

Prompt:

```text
Backfill for last quarter changed historical revenue by 4%.
Decide whether this is expected correction or incident.
```

Expected output:

- before/after reconciliation;
- logic change explanation;
- stakeholder notification;
- rollback or publish decision.

## Spark interactive scenarios

### Scenario SPARK-1: Skewed join

Prompt:

```text
Spark job spends 90% of time on one task.
Data shows customer_id = 0 appears in 40% of rows.
Propose mitigation.
```

Questions:

1. Why does skew hurt?
2. Would broadcast help?
3. Would salting help?
4. What is the correctness risk?
5. What metric proves improvement?

### Scenario SPARK-2: Small files

Prompt:

```text
Lake has 80,000 tiny Parquet files for one month.
Queries are slow.
Design compaction strategy.
```

Expected output:

- target file size;
- partition strategy;
- compaction job;
- downstream impact.

## Kafka interactive scenarios

### Scenario KAFKA-1: Wrong partition key

Prompt:

```text
Events are keyed by random UUID. You need user session ordering.
Choose new key and migration strategy.
```

Questions:

1. What ordering does Kafka guarantee?
2. Why does random key hurt session processing?
3. What happens during key migration?
4. How many partitions are needed?
5. What consumer behavior changes?

### Scenario KAFKA-2: Poison message

Prompt:

```text
Consumer crashes on one malformed event and stops processing.
Design DLQ handling.
```

Expected output:

- validation boundary;
- DLQ schema;
- alert;
- replay/fix process.

## Cloud/IaC interactive scenarios

### Scenario CLOUD-1: Terraform drift

Prompt:

```text
Terraform plan wants to recreate a bucket because someone changed it in UI.
Decide whether to import, revert, or accept replacement.
```

Questions:

1. What is state drift?
2. What data loss risk exists?
3. What should be reviewed before apply?
4. Who is allowed to change infra?
5. What policy prevents recurrence?

### Scenario CLOUD-2: Cost spike

Prompt:

```text
Warehouse cost increased 5x after new dashboard launch.
Investigate and propose controls.
```

Expected output:

- query audit;
- partition/clustering review;
- dashboard refresh frequency;
- budget alert;
- materialization strategy.

## Quality/observability interactive scenarios

### Scenario QUAL-1: Green pipeline, bad data

Prompt:

```text
All jobs succeeded, but dashboard is wrong.
Find missing checks.
```

Questions:

1. What does job success not prove?
2. Which quality dimension failed?
3. What freshness/volume check is missing?
4. What lineage helps identify consumers?
5. What alert should exist?

### Scenario QUAL-2: Alert fatigue

Prompt:

```text
Team receives 40 data alerts per day and ignores them.
Redesign alert policy.
```

Expected output:

- severity definitions;
- owner mapping;
- dedup/suppression;
- actionable message template;
- deletion of low-value alerts.

## Capstone defense form

```text
Project:
Date:

1. What business problem does this solve?
2. Who consumes the data?
3. What are latency requirements?
4. What are data quality requirements?
5. What source failure is most likely?
6. How do you backfill?
7. How do you replay stream data?
8. How do you prevent duplicates?
9. How do you detect silent data issues?
10. What is the most expensive component?
11. What is the biggest security risk?
12. What would break at 10x scale?
13. What did you intentionally not build?
14. What would you change with a team of 3 engineers?
15. What evidence proves this project works?
```

Scoring:

```text
0 = vague / tool-name answer
1 = conceptually correct but no project evidence
2 = correct and tied to implementation
3 = correct, evidence-backed, includes trade-offs and failure modes
```

