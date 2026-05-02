# Quiz — L00-02 Python venv + pyproject + pytest

> [!tip] Правила
> Сначала отвечай вслух, потом раскрывай блок. Ошибки → `anki.csv` и [[80_Gap Log]].

Confidence до начала: ___
Score: ___ / 10

---

> [!question] 1. В чём разница `venv`, `pyenv`, `conda`, `uv`?
> [!success]- Ответ
> `venv` — стандартная либа для **изолированных окружений** для одной версии Python. `pyenv` — менеджер **версий Python** (нескольких на машине). `conda` — пакетный менеджер + окружения, тяжеловесный, силён для CUDA/BLAS. `uv` — современный, в 10–100× быстрее pip, делает всё (версии Python, окружения, зависимости, build).

> [!question] 2. Зачем нужен `pyproject.toml`?
> [!success]- Ответ
> PEP 621/517/518: единый манифест проекта. Заменяет `setup.py` + `requirements.txt` + `setup.cfg` + `Pipfile`. Содержит metadata, зависимости, конфиг тестов и линтеров. Стандарт с 2020+, ожидание любого современного DE.

> [!question] 3. Что такое src-layout и почему он рекомендуется?
> [!success]- Ответ
> `src/<package>/` вместо плоского `<package>/` в корне. Защищает от случайного импорта незаустановленного пакета из текущей директории — тесты гарантированно бьют по установленной копии. Стандарт PyPA.

> [!question] 4. Почему **в директории tests НЕ должен быть `__init__.py`**?
> [!success]- Ответ
> С `__init__.py` pytest относится к ним как к Python-пакету — конфликты имён (`test_utils.py` в двух местах) и проблемы с rootdir. Без `__init__.py` pytest использует rootdir-based discovery — тесты независимы. Конвенция: **`__init__.py` в `src/`, никогда в `tests/`**.

> [!question] 5. Что делает `[project.optional-dependencies]`?
> [!success]- Ответ
> Группы зависимостей по сценариям: `dev` (pytest, ruff, mypy), `docs` (mkdocs), `aws` (boto3). Установка: `pip install -e ".[dev]"`. Production-образ ставит без `dev`, локальная разработка с `dev`.

> [!question] 6. Pinned vs unpinned зависимости — когда что?
> [!success]- Ответ
> В `pyproject.toml` обычно **range** (`pandas >= 2.2`) — гибкость для пользователей библиотеки. В **lock-файле** (`uv.lock`/`poetry.lock`/`pip-tools requirements.txt`) — **точные версии** для воспроизводимости. Для DE-приложения: range в pyproject + lock в git.

> [!question] 7. Что должен проверить smoke-тест?
> [!success]- Ответ
> Минимум: импортируется ли пакет + работает ли публичный API в простейшем сценарии. Цель — поймать «пакет не собирается / __init__.py сломан / отсутствует зависимость» без интеграционных требований. Должен запускаться за < 1 секунды, без сети, без БД.

> [!question] 8. Что делает `[tool.pytest.ini_options]` в pyproject.toml?
> [!success]- Ответ
> Конфиг pytest: `testpaths`, `python_files`, `addopts` (например, `--strict-markers --cov=src/retail360`), markers, filterwarnings. Заменяет `pytest.ini` / `setup.cfg`.

> [!question] 9. Чем `pip install -e .` отличается от `pip install .`?
> [!success]- Ответ
> `-e` (editable) — symlink в `site-packages`, изменения в исходниках сразу видны без переустановки. Используется для разработки. `pip install .` — копия в `site-packages`, изменения в src не видны до повторной установки. В прод-образе — без `-e`.

> [!question] 10. Описание `pyproject.toml` секции `[build-system]` — что туда писать?
> [!success]- Ответ
> Объявляет инструмент сборки. Минимум:
> ```toml
> [build-system]
> requires = ["hatchling"]
> build-backend = "hatchling.build"
> ```
> Альтернативы: `setuptools`, `flit_core`, `pdm-backend`. Без этой секции `pip install` не знает, как собрать проект.

---

## После quiz

- Ошибки → `anki.csv`.
- Confidence < 70% → перепройди sandbox через 24 часа.
- Score 9+/10 + Confidence 85%+ → +1 уровень в [[03_REINFORCEMENT_SYSTEM#Skill heatmap]] для python-tooling.
