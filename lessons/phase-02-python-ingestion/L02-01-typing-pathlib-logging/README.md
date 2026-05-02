---
lesson_code: L02-01
phase: 2
order: 1
title: typing, pathlib, logging — baseline для DE-кода
duration_hours: 1.5
prerequisites: [L00-02]
project: P2
artifacts: [src/retail360/utils/, src/retail360/config.py, logging-baseline.md]
tags: [python, typing, pathlib, logging, baseline, retail-360]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> До типов, pathlib и structured logging твой код «работает у меня» и ломается на CI / в Docker. С ними — он cross-platform, отлавливает class бахов в IDE до прогона, и оставляет читаемый log поток для investigation. Это базовые гигиенические привычки, которые отличают DE-script от data-analyst-блокнота.

## Outcomes

После урока ты можешь:
1. Аннотировать публичные функции типами (включая `Iterable`, `Mapping`, `Optional`, `Path`, `datetime`).
2. Использовать `pathlib.Path` вместо строк для всех файловых операций.
3. Настроить structured logging с `logging.config.dictConfig` — формат, уровень, handlers.
4. Различать `print` (отладка), `logger.info` (operational), `logger.error` (investigation), `raise` (failure).
5. Писать `config.py` с pydantic-settings или dataclass + env vars (без хардкода).

## Prerequisites

- [[L00-02-python-env-and-pytest]] — venv, pyproject, первый pytest.

## Map к каркасу

- [[01_COURSE_MAP#Phase 02]]
- [[02_PROJECT_CATALOG#P2]] — ingestion CLI baseline.

## Концепт

> [!abstract] Mental model
> Python — динамический язык, но DE-pipeline — это **стабильный контракт**: на вход приходят определённые типы, выходит определённое. Type hints + pathlib + logger — это «костыли», которые делают этот контракт явным **в коде**, без необходимости держать в голове или искать в чате полтора месяца спустя. Считай их частью кода, не cosmetic.

### typing — что аннотировать

```python
from collections.abc import Iterable, Mapping
from datetime import datetime
from pathlib import Path

def load_orders(
    source: Path,
    *,
    since: datetime | None = None,
    columns: Iterable[str] = (),
) -> list[dict[str, object]]:
    ...
```

Правила:
1. **Все публичные функции** имеют типы аргументов и return type.
2. **Внутренние** — по желанию, если функция короткая и понятная.
3. **Используй `collections.abc`** (`Iterable`, `Mapping`), а не concrete (`list`, `dict`) — больше гибкости.
4. **`X | None`** вместо `Optional[X]` (Python 3.10+).
5. **`object`** для unknown content из JSON, не `Any` — чтобы mypy ловил случайные операции.

### pathlib — почему вместо строк

```python
# Плохо
input_path = "/data/raw/orders/" + date + ".csv"

# Хорошо
input_path = Path("/data/raw/orders") / f"{date}.csv"
```
Pathlib даёт: `.exists()`, `.parent`, `.suffix`, `.stem`, `.with_suffix()`, `iterdir()`, `glob()`, cross-platform separators. Никаких `os.path.join`, никаких string concatenation.

### logging — basic config

```python
# config/logging.py
import logging
import logging.config

def setup_logging(level: str = "INFO") -> None:
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
                "datefmt": "%Y-%m-%dT%H:%M:%S%z",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "default",
                "stream": "ext://sys.stdout",
            },
        },
        "root": {
            "level": level,
            "handlers": ["console"],
        },
    })
```

### print vs logger

| Что | Когда |
|---|---|
| `print()` | только в `__main__` для CLI-вывода для пользователя |
| `logger.debug` | детали для разработчика, off в проде |
| `logger.info` | один-два события на ingestion (started, completed, N rows) |
| `logger.warning` | unexpected, но recoverable (retry, missing optional field) |
| `logger.error` | failure, операция не выполнена, нужен investigation |
| `raise` | failure + останавливаем |

> [!warning] `print()` в product-коде — антипаттерн
> Stream pollution, нет уровней, нет контекста, нет timestamp. Если ты пишешь `print('debug:', x)` — это logger.debug.

### config.py с env vars

```python
from dataclasses import dataclass
import os
from pathlib import Path

@dataclass(frozen=True)
class Settings:
    data_root: Path
    log_level: str
    api_key: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            data_root=Path(os.environ.get("RETAIL360_DATA_ROOT", "./data")),
            log_level=os.environ.get("RETAIL360_LOG_LEVEL", "INFO"),
            api_key=os.environ["RETAIL360_API_KEY"],  # required, fail fast если нет
        )
```

`frozen=True` = immutable. `from_env` = единая точка чтения. Никаких `os.environ` россыпью по коду.

## Шаги

1. **`templates/utils/__init__.py`** — пустой.
2. **`templates/utils/logging_setup.py`** — basic dictConfig.
3. **`templates/utils/paths.py`** — helpers для data_root, raw, bronze, silver paths.
4. **`templates/config.py`** — Settings dataclass + from_env.
5. **`templates/example_pipeline.py`** — короткий пример, который использует всё вместе: читает CSV, логирует прогресс, сохраняет в parquet.
6. **`templates/test_logging.py`** — проверка, что setup_logging действительно настраивает root logger.
7. Прогон: `python -m retail360.example_pipeline`. Логи должны идти в stdout с timestamp.

## Interactive scenario

> [!warning] Сценарий
> Колега прислал PR со строкой: `path = '/data/raw/' + table_name + '/' + date.replace('-', '/')` и `print(f'Loading {path}')`. Что не так?

> [!success]- Решение
> Три проблемы. (1) **Path concatenation** — на Windows это сломается, точнее, может работать криво на edge-cases. Заменить на `Path('/data/raw') / table_name / date.replace('-', '/')`. (2) **`print` для прогресса** — в production это будет stdout pollution без timestamp/level. Заменить на `logger.info('Loading %s', path)`. (3) **`date.replace('-', '/')`** — неявно зависит от формата исходной даты; если date — datetime/date object, надо `date.strftime('%Y/%m/%d')`. Если string — добавить тип: `date: str` и комментарий о формате (или ещё лучше — типизировать как `datetime.date`).

## AI prompts

> [!example] Senior review
> «Вот мой `config.py` и `logging_setup.py`. Cross-platform? Безопасно ли с secrets? Работает ли с pytest fixtures? Что я мог упустить — перечисли 5 рисков».

## Quiz

→ [[quiz]]

## Anki

→ `anki.csv`. Deck: `DE::Phase02::Python`.

## External repos

→ [[external-repos]]

## Project artifact

`retail-360-data-platform/src/retail360/`:
- `utils/logging_setup.py`
- `utils/paths.py`
- `config.py`

Все последующие модули используют их — единый baseline.

## Exit criteria

- [ ] Все публичные функции в `src/retail360/` имеют type hints.
- [ ] Нет `os.path.join` или string concatenation для путей.
- [ ] Нет `print` в product-коде, только `logger`.
- [ ] `Settings.from_env()` единственная точка чтения env vars.
- [ ] mypy на `src/` проходит (`mypy src/retail360 --strict` — 0 errors).

## Spaced repetition

- D1: повтор разницы logger.info / warning / error / raise.
- D7: добавь типы в любую функцию из своего legacy-проекта; прогон mypy.
- D30: посмотри на свой `src/`, нашёл ли ты использование `print()` — если да, замени.
