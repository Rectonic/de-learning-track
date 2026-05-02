---
lesson_code: L05-09
phase: 5
order: 9
title: dbt в CI — slim CI и state:modified
duration_hours: 2
prerequisites: [L05-02, L03-04]
project: P3
artifacts: [.github/workflows/dbt-ci.yml]
tags: [dbt, ci, slim-ci, state-modified, github-actions]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> 200 models, full `dbt build` 25 min на каждом PR — devs обходят CI. Slim CI: build только модели, которые **изменились в PR**, через `state:modified+`. ×10 быстрее, тот же coverage для changed models.

## Outcomes
- Запускаешь `dbt build --select state:modified+` в GitHub Actions.
- Хранишь `manifest.json` от main как baseline (artifacts/cache).
- Используешь `defer` для unchanged models.
- CI matrix: lint job + slim build job.

## Prerequisites
- [[L05-02-dbt-tests-docs-freshness|L05-02]].
- [[L03-04-github-actions-lint-test|L03-04]].

## Концепт

> [!abstract] Mental model
> Slim CI = «build только то, что changed». dbt сравнивает текущий manifest vs main manifest → находит modified models → `state:modified+` includes downstream. `defer` использует unchanged models из production.

### Workflow

```yaml
# .github/workflows/dbt-ci.yml
name: dbt CI
on:
  pull_request:
    paths: ['dbt/**', 'models/**']

jobs:
  dbt-slim-ci:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install dbt
        run: pip install dbt-duckdb==1.8.*

      - name: Restore prod manifest
        uses: actions/cache@v4
        with:
          path: ./prod-manifest
          key: dbt-prod-manifest-${{ github.event.pull_request.base.sha }}

      - name: dbt deps
        run: dbt deps

      - name: dbt build --slim
        run: |
          dbt build \
            --select state:modified+ \
            --defer \
            --state ./prod-manifest \
            --fail-fast
```

### Anatomy

- `state:modified` — only changed nodes.
- `+` postfix — include downstream dependents.
- `--defer` — use prod for ref'd unchanged models.
- `--state path/` — directory с manifest.json from main.

### Manifest source

Production CI stores `target/manifest.json` после deploy → S3/cache. PR CI восстанавливает.

```yaml
# In production deploy workflow
- name: Upload manifest
  uses: actions/upload-artifact@v4
  with:
    name: prod-manifest
    path: target/manifest.json
```

### Lint job (separate)

```yaml
jobs:
  dbt-lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pip install sqlfluff
      - run: sqlfluff lint models/ --dialect duckdb
```

### Workflow без slim CI (fallback)

Для main / scheduled — full build:
```yaml
on:
  push:
    branches: [main]
  schedule:
    - cron: '0 6 * * *'
jobs:
  dbt-full:
    steps:
      - run: dbt build
```

## Шаги
1. Setup workflow `.github/workflows/dbt-ci.yml`.
2. Make a PR → проверь, что run только changed models.
3. Add `--fail-fast` чтобы остановиться на первой ошибке.
4. Add SQL lint step.

> [!warning] Сценарий
> PR меняет macro `cents_to_dollars`. `state:modified+` показывает только сам macro. Что не так?

> [!success]- Разбор
> Macros не «модели», но downstream models, использующие macro, должны re-build. dbt 1.7+ имеет `state:modified.macros` selector. Use `state:modified+` AND `state:modified.macros+` для full coverage.

## AI prompts

> [!example] Senior review
> «Покажи, как сделать dbt CI который выполняется параллельно для marts/staging и публикует results comment в PR.»

## Quiz
[[L05-09-dbt-ci-slim/quiz|Quiz]]

## Anki
[[L05-09-dbt-ci-slim/anki.csv|anki.csv]]

## External repos
[[L05-09-dbt-ci-slim/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/`: `.github/workflows/dbt-ci.yml` + `dbt-deploy.yml`.

## Exit criteria
- [ ] PR triggers slim CI.
- [ ] Manifest from main используется как baseline.
- [ ] SQL lint job отдельно.
- [ ] Full build на main/scheduled.

## Spaced repetition
- D7: что делает `state:modified+`.
- D30: --defer и --state взаимосвязь.
