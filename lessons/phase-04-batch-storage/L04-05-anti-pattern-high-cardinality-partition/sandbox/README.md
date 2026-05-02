# Sandbox — L04-05 Small files anti-pattern

## Файлы
- `templates/demo_smallfiles.py` — bad vs good partition.

## Run
```bash
python templates/demo_smallfiles.py
```

Output:
```
BAD  (by order_id):   100000 files, list took 0.450s
GOOD (by order_date):     30 files, list took 0.001s
```
