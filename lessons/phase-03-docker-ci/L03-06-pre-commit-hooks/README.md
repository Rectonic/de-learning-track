---
lesson_code: L03-06
phase: 3
order: 6
title: Pre-commit hooks (ruff, black, sqlfluff)
duration_hours: 1
prerequisites: [L03-04]
project: P12
artifacts: [.pre-commit-config.yaml]
tags: [git, pre-commit, lint, formatting]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Forgot to format → CI red → push снова → 5 min повторного запуска. Pre-commit hooks ловят stupid stuff на твоей машине **до** push: format, lint, trailing whitespace, large files. Settings один раз, экономит часы каждую неделю.

## Outcomes
- Конфигурируешь `.pre-commit-config.yaml` с ruff, ruff-format, sqlfluff, basic hooks.
- Устанавливаешь `pre-commit install` — git hook активирован.
- Понимаешь, как `pre-commit autoupdate` обновляет версии.
- Используешь `pre-commit/action` в GitHub Actions для проверки в CI (фаллбэк если разработчик не настроил локально).

## Prerequisites
- [[L03-04-github-actions-lint-test|L03-04]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 3.

## Концепт

> [!abstract] Mental model
> Pre-commit framework — это runner для git hook: при `git commit` запускает список проверок, и если они изменили файлы (auto-fix) — стопает commit, ты git add fix, повторяешь commit. Конфиг в YAML, pinned versions, isolated environments.

### Минимальный config

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.6.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
        args: ["--maxkb=500"]

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.6.9
    hooks:
      - id: ruff
        args: ["--fix"]
      - id: ruff-format

  - repo: https://github.com/sqlfluff/sqlfluff
    rev: 3.1.0
    hooks:
      - id: sqlfluff-fix
        args: ["--dialect=postgres"]
```

### Setup

```bash
pip install pre-commit
pre-commit install   # ставит .git/hooks/pre-commit
pre-commit run --all-files  # запустить вручную
```

### CI fallback

```yaml
- uses: pre-commit/action@v3.0.1
```

Если разработчик забыл install — CI поймает.

## Quiz
[[L03-06-pre-commit-hooks/quiz|Quiz]]

## Anki
[[L03-06-pre-commit-hooks/anki.csv|anki.csv]]

## External repos
[[L03-06-pre-commit-hooks/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `.pre-commit-config.yaml`. README: `pre-commit install` step в setup секции.

## Exit criteria
- [ ] `pre-commit run --all-files` зелёный.
- [ ] `git commit` запускает hooks автоматически.
- [ ] CI fallback `pre-commit/action`.

## Spaced repetition
- D7: что делать если hook stop-нул commit.
