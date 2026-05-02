# Sandbox — L07-02

```bash
python templates/explain_lab.py 2>&1 | tee explain-output.log
```

Анализ output:
1. Q1: `PartitionFilters: [(order_date = 2026-04-15)]` — partition pushdown работает.
2. Q2: `PushedFilters: [EqualTo(status,paid)]` — predicate pushdown в parquet.
3. Q3: видно `Exchange hashpartitioning(country, 8)` — shuffle.
4. Q4: `*BroadcastHashJoin` — маленькая таблица бродкастится.
5. Q5: после autoBroadcastJoinThreshold=-1 → `SortMergeJoin`.

## Acceptance

- [ ] Видишь все 4 типа pushdown в выводе.
- [ ] Различаешь Broadcast vs SortMerge в плане.
- [ ] Заполнил `explain-spark.md` с before/after для какого-то своего запроса.
