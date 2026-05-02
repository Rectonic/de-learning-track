# Sandbox — L04-02 CSV vs Parquet vs ORC

## Файлы
- `templates/bench.py` — генерация 1M orders + benchmark.

## Run
```bash
pip install pyarrow duckdb numpy
python templates/bench.py
```

Output:
```
format     size_mb   median_s
csv          ~140      ~2.5
parquet       ~22     ~0.18
orc           ~20     ~0.20
```

## Заметки
- snappy compression — default Parquet.
- zlib для ORC ≈ снап качеству.
- Replace `bench_data/` files between runs — `make clean`.
