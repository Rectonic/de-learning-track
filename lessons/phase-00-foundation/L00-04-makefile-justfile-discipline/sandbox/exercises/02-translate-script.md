# Exercise 02 — переведи README в Makefile

1. Открой любой репо из `external-repos/CATALOG.md` без Makefile (или со слабым Makefile).
2. Найди в README блок «How to run» / «Quick start».
3. Перепиши все команды как targets: `up`, `seed`, `run`, `test`, `down`.
4. Сохрани в свой fork или просто в `~/scratch/<repo>/Makefile`.
5. Запусти `make help && make up && make test` — должно отработать.

## Размышление

- На что обратить внимание? *Идемпотентность (можно ли повторить), зависимости между targets (`test` требует `seed`?), скрытые env vars (надо ли `.env`).*
- Что бы ты предложил автору как PR? *Добавить свой Makefile + раздел README «Why Makefile» с одной фразой.*
