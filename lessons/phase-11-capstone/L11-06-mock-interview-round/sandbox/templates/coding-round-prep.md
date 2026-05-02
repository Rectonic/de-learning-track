# Coding Round Prep — SQL + Python Cheat Sheet

> Pre-warm before live coding. Re-read this 30 минут before mock. Не зубри — recall structures + syntax patterns.

---

## SQL — top patterns

### 1. Window functions: ranking

```sql
-- Top-3 products per category by revenue
SELECT category, product_id, revenue
FROM (
  SELECT
    category,
    product_id,
    revenue,
    ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rn
  FROM products
) ranked
WHERE rn <= 3;
```

**Variants:**
- `ROW_NUMBER` — strict 1, 2, 3 (no ties).
- `RANK` — 1, 2, 2, 4 (gaps after ties).
- `DENSE_RANK` — 1, 2, 2, 3 (no gaps).

**Edge cases to mention:**
- Ties tied — какой ROW_NUMBER deterministic? (no — add tie-break column в ORDER BY).
- Single-row partitions — все work as expected.
- NULL в ORDER BY column — treated as biggest by default (or smallest in some dialects).

### 2. Window functions: running totals + lag/lead

```sql
-- Running revenue by date + day-over-day change
SELECT
  date,
  daily_revenue,
  SUM(daily_revenue) OVER (ORDER BY date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total,
  daily_revenue - LAG(daily_revenue) OVER (ORDER BY date) AS dod_change
FROM daily_sales;
```

**Edge cases:**
- LAG returns NULL on first row — handle с COALESCE if needed.
- ROWS vs RANGE — ROWS is row-position-based, RANGE is value-based.

### 3. Gaps and islands

```sql
-- Detect continuous login streaks per user
WITH user_events AS (
  SELECT
    user_id,
    login_date,
    login_date - INTERVAL '1 day' * ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) AS group_key
  FROM logins
)
SELECT
  user_id,
  MIN(login_date) AS streak_start,
  MAX(login_date) AS streak_end,
  COUNT(*) AS streak_length
FROM user_events
GROUP BY user_id, group_key;
```

**Trick:** subtract row_number from date — same group_key for consecutive days.

### 4. Self-join: cohort retention

```sql
-- Day-7 retention rate
WITH d0 AS (
  SELECT user_id, DATE_TRUNC('day', signup_at) AS cohort_date
  FROM users
),
d7_active AS (
  SELECT DISTINCT user_id, DATE_TRUNC('day', event_at) AS active_date
  FROM events
)
SELECT
  cohort_date,
  COUNT(DISTINCT d0.user_id) AS cohort_size,
  COUNT(DISTINCT CASE WHEN d7_active.active_date = cohort_date + 7 THEN d0.user_id END) AS retained,
  retained::float / cohort_size AS retention_rate
FROM d0
LEFT JOIN d7_active USING (user_id)
GROUP BY cohort_date;
```

### 5. Dedup via window

```sql
-- Keep latest version of each order (by updated_at)
SELECT order_id, status, amount, updated_at
FROM (
  SELECT
    *,
    ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC) AS rn
  FROM orders
) t
WHERE rn = 1;
```

**Mention:** vs DISTINCT ON in Postgres, SELECT FIRST_VALUE in some dialects.

### 6. JSON unnesting (modern SQL)

```sql
-- Postgres: extract array of skills per user
SELECT
  user_id,
  jsonb_array_elements_text(skills) AS skill
FROM user_profiles
WHERE skills IS NOT NULL;
```

---

## Python — top patterns

### 1. Dict aggregation

```python
from collections import defaultdict

def revenue_by_category(orders: list[dict]) -> dict:
    """Aggregate revenue per category."""
    totals = defaultdict(float)
    for order in orders:
        totals[order['category']] += order['amount']
    return dict(totals)
```

**Edge cases:**
- Empty input → empty dict.
- Missing 'category' key → KeyError vs `.get('category', 'unknown')`.
- Float precision — use Decimal для money.

### 2. Generator чтения large file

```python
from typing import Iterator

def read_records(file_path: str) -> Iterator[dict]:
    """Yield records one-by-one without loading file into memory."""
    import csv
    with open(file_path) as f:
        for row in csv.DictReader(f):
            yield row

# Usage — memory-efficient
for record in read_records('orders.csv'):
    process(record)
```

**Mention:** `with` ensures file handle closed even on exception.

### 3. API client с pagination + retry

```python
import time
import requests
from typing import Iterator

def fetch_paginated(url: str, max_retries: int = 3) -> Iterator[dict]:
    """Fetch paginated API endpoint с exponential backoff retry."""
    next_url = url
    while next_url:
        for attempt in range(max_retries):
            try:
                response = requests.get(next_url, timeout=30)
                response.raise_for_status()
                payload = response.json()
                yield from payload['data']
                next_url = payload.get('next_page')
                break
            except requests.HTTPError as e:
                if e.response.status_code == 429 or e.response.status_code >= 500:
                    sleep_time = 2 ** attempt
                    time.sleep(sleep_time)
                else:
                    raise
        else:
            raise RuntimeError(f"Failed after {max_retries} retries")
```

**Edge cases to discuss:**
- What if `data` key missing? → defensive get + default.
- What if API returns malformed JSON? → catch JSONDecodeError separately.
- What if next_url loops infinitely? → cap iterations.

### 4. Dedup в memory

```python
def dedup_by_key(records: list[dict], key: str) -> list[dict]:
    """Keep only first occurrence per key value."""
    seen = set()
    result = []
    for record in records:
        if record[key] not in seen:
            seen.add(record[key])
            result.append(record)
    return result
```

**Variants:**
- "Keep latest" → sort by timestamp first.
- "Keep all с count" → use Counter from collections.

### 5. Idempotent processing с manifest

```python
import json
import hashlib
from pathlib import Path

def process_idempotent(file_path: str, manifest_path: str = 'manifest.json'):
    """Skip file if already processed."""
    file_hash = hashlib.sha256(Path(file_path).read_bytes()).hexdigest()
    manifest = json.loads(Path(manifest_path).read_text()) if Path(manifest_path).exists() else {}

    if file_hash in manifest:
        print(f"Skipping {file_path} — already processed at {manifest[file_hash]}")
        return

    # ... actual processing ...

    manifest[file_hash] = str(datetime.now())
    Path(manifest_path).write_text(json.dumps(manifest, indent=2))
```

---

## Distributed concepts (verbal Q&A)

### Skew

**Question:** "Spark job slow, one task takes 90% of time. Why?"

**Answer:** Data skew — one partition имеет vastly more rows than others. Common causes: skewed join key (e.g., 80% NULL or 1 hot user_id). Mitigations: (a) salting — append random 1-100 to skew key, group/agg, then dedup. (b) broadcast join — if dim table fits memory, broadcast vs shuffle. (c) skew hint в Spark 3+ (`/*+ SKEW(...) */`).

### Broadcast vs shuffle join

**Question:** "When use broadcast join vs shuffle?"

**Answer:** Broadcast — small table (default <10MB Spark) sent to every executor. No shuffle, fast. Shuffle (sort-merge) — both tables partitioned by join key, network-heavy. Rule: if one side <10-100MB → broadcast; else shuffle. Force с `broadcast()` hint.

### Idempotent batch design

**Question:** "How design batch job to be idempotent?"

**Answer:** (1) Manifest tracking processed inputs (file hash или watermark timestamp). (2) Output overwrite by partition — DELETE+INSERT for affected dates only. (3) UPSERT/MERGE for entity-keyed data. (4) Use Iceberg/Delta — ACID guarantees prevent partial writes. Test: re-run pipeline twice, output identical.

### Backpressure в streaming

**Question:** "Producer faster than consumer — что delает?"

**Answer:** Backpressure handling. Spark Structured Streaming auto-backpressure via `spark.streaming.backpressure.enabled`. Adjusts maxRatePerPartition based on processing time. Without backpressure: lag accumulates, OOM eventually. Monitoring: track event_time vs current_time gap (lag в ms).

### Exactly-once semantics

**Question:** "Spark Streaming gives exactly-once?"

**Answer:** Spark Structured Streaming gives exactly-once **only with idempotent sinks** (Iceberg/Delta) and stable source offsets (Kafka). Without idempotent sink — at-least-once с possible duplicates. Flink gives true exactly-once via checkpointing — preferred if exact-once critical. Honest answer: I use Spark с idempotent Iceberg sinks; if exactly-once required at sink boundary, Flink is better choice (ADR-0013 trigger).

---

## Communication patterns во время coding

**Before typing first character:**
1. "Let me confirm: input is X format, output is Y. Correct?"
2. "Edge cases I want to handle: NULL? duplicates? empty input?"
3. "Approach I'll take: [verbal narration]. Trade-off vs [alternative]: [reason]."

**While typing:**
- "Now I'll write the WHERE clause to filter X."
- If stuck > 30s: "Hmm, let me think out loud. The challenge is X. I could try Y or Z."

**After working code:**
- "Let me test mentally: input [example], expected [example], my code returns [trace]."
- "Edge case: empty input — my code returns [...]. Handles correctly?"
- "Optimization possible: currently O(n²). With hashmap, O(n)."

---

## Pre-mock checklist

- [ ] Re-read SQL window functions section.
- [ ] Re-read Python generator + dedup patterns.
- [ ] Have IDE / DataLemur / DBFiddle open ready.
- [ ] Phone silenced, notifications off.
- [ ] Watercup, paper, pen ready.
- [ ] Verbal warmup: "let's clarify the schema first..." — say it out loud once.

## During-mock anti-patterns

- ❌ Silent typing — verbalize every non-trivial choice.
- ❌ Ignoring edge cases — surface them before completing function.
- ❌ Over-engineering — interviewer rarely wants production-ready, wants correct + clear.
- ❌ Giving up after 1-2 minutes stuck — try simpler approach first.
- ❌ Asking "is this right?" mid-coding — state confidence: "I think this works for happy path; let me verify edge cases".
