---
lesson_code: L00-02
phase: 0
order: 2
title: Python venv + pyproject + pytest
duration_hours: 2
prerequisites: [L00-01]
project: P0
artifacts:
  - retail-360-data-platform/pyproject.toml
  - retail-360-data-platform/src/retail360/__init__.py
  - retail-360-data-platform/tests/test_smoke.py
  - retail-360-data-platform/.python-version
tags: [python, packaging, pytest, foundation, retail-360]
status: draft
last_reviewed: 2026-04-27
---

# L00-02 — Python venv + pyproject + pytest

> [!info] Зачем этот урок
> Аналитики ставят пакеты в системный Python и сталкиваются с «у меня работает». DE-стандарт: **изолированное окружение для каждого проекта + явный pyproject.toml + работающий pytest с первого дня**. Без этого CI, Docker и shipping в продакшн начинаются с боли.

## Outcomes

После урока ты можешь:
- объяснить разницу между `venv`, `pyenv`, `conda` и `uv` за 30 секунд;
- инициализировать `pyproject.toml` с PEP 621 metadata, dev-dependencies и entry-point;
- запустить `pytest` с конфигом и одним passing test за 1 команду на чистой машине;
- объяснить, почему `__init__.py` нужен (или не нужен) в твоей структуре пакета.

## Prerequisites

- [[L00-01-git-as-engineering-tool]]

## Map к каркасу

- Фаза: [[01_COURSE_MAP#Фаза 0]]
- Проект: [[02_PROJECT_CATALOG#P0 Engineering baseline]]

## Концепт

> [!abstract] Mental model
> `pyproject.toml` — это **манифест проекта**. Он описывает имя пакета, зависимости, как тестировать, как линтить. Один файл вместо `setup.py` + `requirements.txt` + `setup.cfg` + `Pipfile`. Стандарт PEP 621 + 517/518.

### Стек 2026 для DE-Python

- **Менеджер версий Python**: `pyenv` (универсален) или `uv python install` (быстрее, новее).
- **Менеджер окружений и зависимостей**: `uv` (рекомендуется в курсе, в 10–100× быстрее pip) либо стандартный `venv` + `pip`.
- **Сборка/публикация**: `hatchling` или `setuptools` через `pyproject.toml`.
- **Тесты**: `pytest` + `pytest-cov` + `pytest-xdist` (параллельно).
- **Линтеры/форматтеры**: `ruff` (заменяет flake8/black/isort).
- **Типы**: `mypy` (опционально — стартуем без, добавим в L02-01).

В курсе используем **`uv`** как primary, с упоминанием `venv` как fallback. Установка: https://docs.astral.sh/uv/.

### Структура пакета (src layout)

```
retail-360-data-platform/
  pyproject.toml
  src/
    retail360/
      __init__.py
      ingestion/__init__.py
      transforms/__init__.py
  tests/
    test_smoke.py
    conftest.py
  .python-version       # для pyenv/uv
```

`src/`-layout (вместо плоского) защищает от случайного импорта пакета из текущей директории, минуя установку. Стандарт PyPA с 2020.

### Почему не conda

Conda — менеджер пакетов и окружений. Хорош для data-science с тяжёлыми бинарниками (CUDA, BLAS). Для DE с обычными wheel'ами `uv`/`venv` быстрее, легче встраивается в Docker, не конфликтует с системным Python. Не используем в курсе.

## Шаги

1. Установи `uv`: `curl -LsSf https://astral.sh/uv/install.sh | sh`.
2. В `retail-360-data-platform/`: `make init` из `sandbox/` (создаст `pyproject.toml`, `src/retail360/`, `tests/`).
3. `uv sync` — создаст `.venv/` и установит зависимости.
4. `uv run pytest` — должно показать 1 passing test.
5. Добавь второй тест из `sandbox/exercises/02-add-test.md`.
6. Закоммить: `feat(python): scaffold package with pyproject and pytest`.

## Interactive scenario

> [!warning] Сценарий
> Коллега-аналитик присылает ноутбук, где он ставил `pip install pandas requests great-expectations` глобально. Просит «помочь обернуть это в нормальный Python-проект». С чего начнёшь?

> [!success]- Разбор
> 1. Узнай Python-версию: `python --version`. Закрепи через `.python-version`.
> 2. Создай `pyproject.toml` с PEP 621 metadata. Зависимости в `[project] dependencies`.
> 3. Импорты ноутбука → переноси в `src/<package>/`. Логика → функции, не cell-by-cell.
> 4. Минимум один smoke-тест: импорт + вызов одной функции.
> 5. `uv sync && uv run pytest` должен проходить с чистого клона.
> 6. Только потом думай об остальном (CI, Docker — это L00-04, L03-01, L03-04).

## AI prompts

> [!example] Socratic check
> «Я только что прошёл урок про pyproject.toml и pytest. Задай 5 вопросов: src vs flat layout, разница `dependencies` и `optional-dependencies`, зачем conftest.py, что делает `[tool.pytest.ini_options]`, почему `__init__.py` в tests может ломать pytest. После каждого ответа — оценка 0–3.»

> [!example] Senior code review
> Скопируй свой `pyproject.toml`. «Сделай review как senior Python DE. Ищи: pinned vs unpinned зависимости, отсутствие test extras, отсутствие entry_points, неправильный layout. Покажи `before/after` diff с обоснованием.»

## Quiz

См. [[quiz]].

## Anki

См. `anki.csv`. Deck: `DE::Phase00::python`.

## External repos

См. [[external-repos]].

## Project artifact

После урока в `retail-360-data-platform`:
- `pyproject.toml` с `[project]`, `[project.optional-dependencies]`, `[tool.pytest.ini_options]`, `[tool.ruff]`.
- `src/retail360/__init__.py` (с `__version__ = "0.1.0"`).
- `tests/test_smoke.py` (импортирует пакет и проверяет версию).
- `tests/conftest.py` (пустой, готов для fixtures).
- `.python-version` с конкретной версией (например, `3.12`).
- `uv.lock` (или `requirements.lock` если без uv).

## Exit criteria

- [ ] `uv sync && uv run pytest` запускается на чистом клоне без ошибок.
- [ ] `pyproject.toml` содержит описание `[project]` (name, version, description, authors, requires-python).
- [ ] Минимум 1 passing test, использующий публичный API пакета.
- [ ] `tests/__init__.py` отсутствует (тесты — не пакет).
- [ ] 5 Anki-карточек добавлены.

## Spaced repetition

- **D1**: пройти quiz без подсказок.
- **D7**: добавить второй модуль (`src/retail360/utils.py` с функцией) и его тест.
- **D30**: настроить тот же setup на чужом репо (например, форк https://github.com/dbt-labs/jaffle_shop) — скорость должна быть ≤ 10 минут.
