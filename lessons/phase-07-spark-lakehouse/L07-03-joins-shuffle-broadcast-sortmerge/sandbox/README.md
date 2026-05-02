# Sandbox — L07-03

```bash
python templates/join_strategies.py 2>&1 | tee join-output.log
```

В выводе:
- Q1 → `BroadcastHashJoin` (default).
- Q2 → `SortMergeJoin` (forced через threshold -1).
- Q3 → `BroadcastHashJoin` (через hint).

В Spark UI видишь разницу stage durations.

## Acceptance

- [ ] Все 3 explain'а выводят разные join types.
- [ ] Понимаешь, как `broadcast()` hint и threshold взаимодействуют.
- [ ] Запомнил, что AQE может в runtime решить иначе.
