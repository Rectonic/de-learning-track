# Exercise 01 — добавь свой target

1. Добавь target `make logs` в Makefile, который показывает последние 200 строк логов всех контейнеров (`docker compose logs --tail 200`).
2. Добавь target `make ps` со статусом контейнеров.
3. Прогон `make help` — оба target в списке с описаниями.
4. Прогон `make logs` дважды — оба раза работает (идемпотентность).
5. Закоммить: `build(make): add logs and ps targets`.

## Размышление

- Почему важен self-documenting help? *Документация в README устаревает за неделю. `make help` парсит сам Makefile — всегда актуально.*
