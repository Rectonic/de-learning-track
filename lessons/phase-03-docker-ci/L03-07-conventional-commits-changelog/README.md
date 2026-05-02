---
lesson_code: L03-07
phase: 3
order: 7
title: Conventional commits + changelog
duration_hours: 1
prerequisites: [L03-04]
project: P12
artifacts: [CHANGELOG.md, release-please workflow]
tags: [git, commits, semver, release]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Через год без commit discipline никто не понимает, что было в `git log`. Conventional Commits — простая префикс-конвенция (`feat:`, `fix:`, `docs:`), которая даёт parse-able history → автоматический CHANGELOG → автоматический semver bump → release-please.

## Outcomes
- Пишешь commits в формате Conventional Commits.
- Понимаешь маппинг типов в semver bump (`feat` → minor, `fix` → patch, `BREAKING CHANGE` → major).
- Подключаешь `release-please` или ручной CHANGELOG generator.
- Используешь `commitizen` для interactive commit prompts (опционально).

## Prerequisites
- [[L03-04-github-actions-lint-test|L03-04]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 3.

## Концепт

> [!abstract] Mental model
> Commit message = публичная документация изменения. Конвенция превращает свободный текст в структуру, которую парсят инструменты. Цель — `git log --oneline` читается как changelog.

### Conventional commits format

```
<type>(<scope>): <short description>

<body — optional>

<footer — optional, BREAKING CHANGE here>
```

Типы:
- `feat:` — новая функциональность → minor bump.
- `fix:` — bug fix → patch bump.
- `docs:` — документация только.
- `chore:` — build, deps update.
- `refactor:` — рефакторинг без functional change.
- `test:` — добавление/правка тестов.
- `perf:` — performance improvement.

`BREAKING CHANGE: ...` в footer (или `feat!:`) → major bump.

### Примеры

```
feat(api): add /orders endpoint
fix(parser): handle empty input array
docs(readme): clarify setup steps
feat(auth)!: drop legacy basic auth

BREAKING CHANGE: basic auth removed, use OAuth.
```

### release-please

Действие, которое читает историю с last release tag, генерит CHANGELOG, открывает release PR. Merge — git tag создаётся, release publish-ится.

## Шаги
1. `templates/release-please.yml` — workflow.
2. Старт: write `feat: initial commit` и push в main.
3. Через несколько коммитов release-please откроет PR с CHANGELOG.
4. Merge PR → tag и release.

## Quiz
[[L03-07-conventional-commits-changelog/quiz|Quiz]]

## Anki
[[L03-07-conventional-commits-changelog/anki.csv|anki.csv]]

## External repos
[[L03-07-conventional-commits-changelog/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: CONTRIBUTING.md с rules + `.github/workflows/release-please.yml` + автоматически генерируемый CHANGELOG.md.

## Exit criteria
- [ ] CONTRIBUTING.md с примерами commit messages.
- [ ] release-please workflow подключён.
- [ ] Первый release с автогенерированным CHANGELOG.

## Spaced repetition
- D7: маппинг type → semver bump.
- D30: на ревью PR — формат title?
