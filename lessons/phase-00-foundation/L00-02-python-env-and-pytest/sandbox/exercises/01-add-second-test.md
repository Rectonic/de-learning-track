# Exercise 01 — добавь второй тест

1. В `src/retail360/__init__.py` добавь функцию:
   ```python
   def cents_to_dollars(cents: int) -> float:
       if cents < 0:
           raise ValueError("cents must be non-negative")
       return cents / 100
   ```
2. В `tests/test_smoke.py` добавь два теста:
   - `cents_to_dollars(199)` → `1.99`.
   - Передача `-1` поднимает `ValueError`.
3. `uv run pytest -v` — оба теста зелёные.
4. Закоммить: `feat(retail360): add cents_to_dollars helper with tests`.

## Размышление

- Почему мы пишем тест, который проверяет ошибку? *Потому что граничные условия — наиболее частые баги в реальной обработке.*
- Почему один тест на error-path, а не один комбинированный? *Атомарность теста: если упадёт, видно сразу что именно.*
