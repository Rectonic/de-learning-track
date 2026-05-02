# Sandbox — L07-01

```bash
python -m venv .venv-spark && source .venv-spark/bin/activate
pip install pyspark
python templates/aggregations.py
```

Открой http://localhost:4040 пока процесс жив → Jobs → Stages → Tasks.

Эксперименты:
- Поменяй `shuffle.partitions` на 200 → запусти → сравни время.
- Закомментируй `.filter` → посмотри `explain()` — predicate pushdown изменился?
- Поменяй на `master("local[1]")` — параллелизм 1 → должно быть медленнее.

## Acceptance

- [ ] `aggregations.py` выводит таблицу с revenue per country.
- [ ] Видишь Spark UI и понимаешь stages/tasks.
- [ ] Прочитал `explain()` output и нашёл `PartitionFilters` или `PushedFilters`.
