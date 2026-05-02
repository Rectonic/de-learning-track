# Sandbox — L07-10

```bash
pip install duckdb pyspark==3.5.0
python templates/bench.py
```

Скрипт:
- Генерирует ~5M строк (~100MB Parquet) в `/tmp/retail360-spark/bench-lab/orders/`.
- Прогоняет одинаковый `GROUP BY country, order_date SUM(amount)` в DuckDB и Spark по 3 раза.
- Печатает median wall time и peak RSS.

Настрой `ROWS` для эксперимента: 1M (laptop), 50M (workstation), 500M (workstation с 64GB RAM — на этом месте Spark начнёт догонять / обгонять).

## Acceptance

- [ ] На 5M строках DuckDB заметно (3–5×) быстрее Spark.
- [ ] Понимаешь, откуда берётся разница (JVM startup + shuffle vs in-process columnar).
- [ ] Записал результаты в `benchmarks/spark-vs-duckdb.md` (создай руками рядом с sandbox/).
- [ ] Можешь объяснить, на каком ROWS-пороге Spark начнёт побеждать (RAM / partition count).
