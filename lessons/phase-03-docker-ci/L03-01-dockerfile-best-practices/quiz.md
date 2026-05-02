# Quiz — L03-01 Dockerfile

> Confidence до: __ / 5

> [!question] 1. Зачем multi-stage build?
> [!success]- Ответ
> Builder stage имеет gcc/headers (compile time), runtime stage — slim image только с installed пакетами и кодом. Image size падает с 1GB+ до 100-150MB.

> [!question] 2. Порядок: COPY src/ vs COPY pyproject.toml — что первое?
> [!success]- Ответ
> pyproject.toml + requirements первое. Они меняются редко, layer cached. src/ последним — меняется на каждый commit, и не invalidate-ит pip install layer.

> [!question] 3. Зачем USER appuser?
> [!success]- Ответ
> Не root в контейнере. Если уязвимость в зависимости позволит execute code — она в контексте appuser. Container escape сложнее, blast radius меньше.

> [!question] 4. .dockerignore — что туда?
> [!success]- Ответ
> .git, .venv, __pycache__, *.pyc, data/, .env, .pytest_cache. Без него `COPY . /app` тащит весь репо в context — build долгий и можно случайно затащить секреты.

> [!question] 5. `FROM python:3.12-slim` — что не так?
> [!success]- Ответ
> Тег «уезжает» — `3.12.5` сегодня станет `3.12.6` завтра. Production: pin minor (`3.12.5-slim-bookworm`) или sha digest для full immutability.

> [!question] 6. Почему `pip install --no-cache-dir`?
> [!success]- Ответ
> Иначе wheel cache (~100MB) остаётся в layer. В runtime он не нужен — лишний размер. `--no-cache-dir` вычищает.

> [!question] 7. Один image — один процесс. Зачем?
> [!success]- Ответ
> Каждая ответственность в своём image: web, worker, cron — отдельные. Logs не смешиваются, scaling независимый, restart не задевает другие. Композиция через compose/k8s.

> Confidence после: __ / 5
