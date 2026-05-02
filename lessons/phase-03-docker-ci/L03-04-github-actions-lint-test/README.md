---
lesson_code: L03-04
phase: 3
order: 4
title: GitHub Actions — lint + test
duration_hours: 2
prerequisites: [L03-01]
project: P12
artifacts: [.github/workflows/ci.yml, status badge]
tags: [github-actions, ci, lint, pytest, ruff]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> CI ловит баги до тебя. Каждый commit — `ruff` + `mypy` + `pytest`. PR не мерджится без green CI. Этот урок: рабочий `ci.yml`, который запускается на push/PR, кэширует pip cache, рисует статус-бейдж в README.

## Outcomes
- Пишешь GitHub Actions workflow с `lint` и `test` jobs.
- Используешь `actions/setup-python` + cache для pip.
- Запускаешь параллельные jobs (lint, test).
- Добавляешь status badge в README.
- Понимаешь triggers: `push`, `pull_request`, `workflow_dispatch`.

## Prerequisites
- [[L03-01-dockerfile-best-practices|L03-01]].
- [[L02-05-tests-unit-integration-fixtures|L02-05]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 3.

## Концепт

> [!abstract] Mental model
> CI = автоматический code reviewer + linter + test runner. Бесплатно гоняется в облаке GitHub. Workflow = YAML, jobs = шаги, steps = команды. Каждый job выполняется на свежем VM (`ubuntu-latest`) — окружение известно. Cache (pip, npm) ускоряет повторные runs.

### Минимальный workflow

```yaml
name: CI
on:
  push:
    branches: [main]
  pull_request:

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements-dev.txt
      - run: ruff check .
      - run: mypy src/

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements.txt -r requirements-dev.txt
      - run: pytest -v --cov=src --cov-report=xml
```

### Pin actions

Используй `@v4` minimum, лучше — sha digest для security (`@a1b2c3...`). Прямой `@main` — расходящийся behavior, возможно supply chain.

### Branch protection

После того как CI работает: на GitHub в `Settings → Branches` поставь `main` как protected, требуй passing CI перед merge. Без этого CI косметический.

## Шаги
1. `templates/.github/workflows/ci.yml` — два jobs.
2. Push в репо, открой Actions tab — ждёшь green checks.
3. Добавь status badge в README: `![CI](https://github.com/USER/REPO/actions/workflows/ci.yml/badge.svg)`.
4. Settings → Branch protection: required `lint` и `test`.

## Quiz
[[L03-04-github-actions-lint-test/quiz|Quiz]]

## Anki
[[L03-04-github-actions-lint-test/anki.csv|anki.csv]]

## External repos
[[L03-04-github-actions-lint-test/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/.github/workflows/`: `ci.yml` (lint + test). README с badge.

## Exit criteria
- [ ] CI запускается на push и PR.
- [ ] Lint и test — отдельные jobs (parallel).
- [ ] Pip cache работает (вторая итерация — быстрее).
- [ ] Branch protection включена.
- [ ] Status badge в README.

## Spaced repetition
- D1: чем отличается push от pull_request trigger.
- D7: где cache хранится между runs.
