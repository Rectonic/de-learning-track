# Sandbox — L10-03

## Setup

```bash
pip install "great-expectations>=0.18,<1.0"
mkdir -p gx_project/sandbox && cd gx_project/sandbox
great_expectations init
# Подтверди создание директории great_expectations/
```

Сгенерируй больше тестовых данных (>100 rows для row count expectation):
```bash
# в sandbox/
python -c "
import csv, random
random.seed(42)
countries = ['US','CA','UK','DE','FR']
with open('templates/orders_sample.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['order_id','user_id','country','amount','ts','email'])
    for i in range(500):
        w.writerow([f'ord-{i:05d}', f'usr-{i%100:03d}',
                    random.choice(countries), round(random.uniform(5, 1000), 2),
                    1714298400000 + i*1000, f'u{i}@example.com'])
"
```

## Build suite

```bash
python templates/build_suite.py
# Saved suite 'orders_v1' with 6 expectations
```

## Run checkpoint

```bash
python templates/run_checkpoint.py
# Checkpoint success: True
# Data Docs built.
```

Открой в браузере:
```
file://$(pwd)/great_expectations/uncommitted/data_docs/local_site/index.html
```

## Failure case

Сломай данные — добавь NULL `order_id`:
```python
# В orders_sample.csv замени одну строку: order_id=,usr-007,...
```

Запусти снова → checkpoint должен FAIL.

## Acceptance

- [ ] `great_expectations/` структура создана.
- [ ] Suite `orders_v1` с 6+ expectations.
- [ ] Checkpoint `orders_daily_validation` зарегистрирован.
- [ ] Run на здоровых данных → success=True.
- [ ] Run на сломанных данных → success=False + ненулевой exit code.
- [ ] Data Docs HTML открывается, видны passed/failed expectations.
