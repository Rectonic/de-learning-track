# Sandbox — L02-10 Synthetic Retail 360 generator

## Файлы
- `templates/generate_retail360.py` — typer CLI: customers/products/stores/orders/items.
- `templates/test_generator.py` — reproducibility, RI, status distribution.

## Запуск
```bash
pip install faker pyarrow typer pytest

# Маленький набор для тестов
python templates/generate_retail360.py --seed 42 --customers 100 --products 50 --stores 5 --orders 200 --out ./data/seed-small

# Полный (~5 минут на ноуте)
python templates/generate_retail360.py --seed 42 --out ./data/seed

pytest templates/test_generator.py -v
```
