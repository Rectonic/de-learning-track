---
lesson_code: L02-05
phase: 2
order: 5
title: Tests — unit, integration, fixtures
duration_hours: 2
prerequisites: [L02-03]
project: P2
artifacts: [conftest.py, test_*.py, vcr cassettes]
tags: [python, pytest, testing, fixtures, vcr]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Без тестов pipeline ломается тихо — баги доходят до прод и проявляются ночью. С плохими тестами ломается громко, но причину найти невозможно. Этот урок — минимальный набор pytest-практик: фикстуры, tmp_path, monkeypatch, mock внешних API через vcr/respx, и понимание разницы unit vs integration.

## Outcomes
- Пишешь pytest fixtures и переиспользуешь их через `conftest.py`.
- Используешь `tmp_path` для file-system изоляции тестов.
- Подменяешь env через `monkeypatch.setenv`.
- Различаешь unit (без сети, без диска) от integration (с docker compose).
- Записываешь HTTP-кассеты через `vcrpy` для replay-able integration tests.
- Маркируешь медленные тесты `@pytest.mark.slow` и исключаешь их из default run.

## Prerequisites
- [[L02-03-api-client-pagination-retries|L02-03]] — есть что тестировать (API client).

## Map к каркасу
- [[01_COURSE_MAP]] Phase 2.

## Концепт

> [!abstract] Mental model
> Пирамида тестов: много **unit** (миллисекунды, изолированные) → меньше **integration** (секунды, с реальной БД через testcontainers/compose) → совсем чуть-чуть **e2e** (минуты, full pipeline). На каждом уровне подменяешь дороже, чем на следующем — unit мокает API, integration ходит в локальный Postgres, e2e гоняет полный DAG.

### Pytest building blocks

| Конструкция | Зачем |
|---|---|
| `def test_xxx(...)` | сам тест |
| `@pytest.fixture` | подготовка/teardown |
| `tmp_path` (built-in) | временная папка, авто-cleanup |
| `monkeypatch` (built-in) | env, attrs, cwd подменить и откатить |
| `capsys` (built-in) | захват stdout/stderr |
| `caplog` (built-in) | захват логов |
| `parametrize` | один тест × N кейсов |
| `conftest.py` | общие фикстуры |
| `pytest.mark.slow` | селектор для skip-а в CI fast lane |

### Категории fixtures по scope

- `function` (default) — каждый тест свой инстанс. Безопаснее всего.
- `module` — на файл. Для дорогих setup типа DB connection.
- `session` — на весь run. Для testcontainer-ов.

### Unit vs integration

```
Unit:        respx mock httpx → ничего не открывает порт
Integration: docker compose up postgres → реальный SQL
E2E:         весь pipeline → реальный orchestrator + storage
```

Маркируй: `@pytest.mark.integration` и в `pyproject.toml`:
```toml
[tool.pytest.ini_options]
markers = ["slow", "integration"]
addopts = "-m 'not slow and not integration'"
```

Тогда `pytest` — быстрый, `pytest -m integration` — полный.

### VCR для HTTP

`vcrpy` записывает реальный HTTP-вызов в YAML «cassette» при первом прогоне, дальше replay-ит без сети. Удобно для integration tests против внешних API: один раз записал — миллион раз воспроизвёл. **Чисти PII из кассет** — это коммитится в репо.

## Шаги
1. `templates/conftest.py` — общие fixtures: `tmp_data_dir`, `mock_settings`.
2. `templates/test_with_tmp_path.py` — пример с tmp_path.
3. `templates/test_with_monkeypatch.py` — пример с подменой env.
4. `templates/test_parametrize.py` — table-driven test.
5. Запусти `pytest -v` и `pytest -m integration` отдельно.

## Interactive scenario

> [!warning] Scenario
> Тест `test_writer.py` пишет в `/tmp/data/output.json`. На CI прошёл, локально упал. Что не так?

> [!success]- Разбор
> Тест трогает реальный `/tmp/data/` — на CI он пуст, локально остался файл от прошлого прогона, и тест либо падает на `FileExistsError`, либо проходит fluky. Фикс: использовать `tmp_path` fixture — pytest создаёт уникальную папку на тест и чистит после.

## AI prompts

> [!example] Pair-test
> «Вот функция X. Сгенерируй pytest table-driven test через `parametrize` с 5 кейсами: happy path, empty input, malformed input, boundary, very long input. Объясни рассуждение для каждого.»

## Quiz
[[L02-05-tests-unit-integration-fixtures/quiz|Quiz: 8 вопросов]]

## Anki
[[L02-05-tests-unit-integration-fixtures/anki.csv|anki.csv]]

## External repos
[[L02-05-tests-unit-integration-fixtures/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/tests/`: `conftest.py` с переиспользуемыми фикстурами, разделение unit/integration, vcr cassettes для API tests.

## Exit criteria
- [ ] `conftest.py` с минимум 2 фикстурами.
- [ ] Один тест с `tmp_path`, один с `monkeypatch.setenv`, один `parametrize` с >=3 кейсами.
- [ ] `pyproject.toml` с custom markers и default `addopts`.
- [ ] `pytest --collect-only` показывает все тесты.

## Spaced repetition
- D1: scope fixtures.
- D7: vcr vs respx — когда что.
- D30: на ревью — где `tmp_path` забыли.
