# Sandbox — L03-04 GitHub Actions CI

## Файлы
- `templates/ci.yml` — два jobs: lint + test, parallel.

## Setup
1. Скопируй `templates/ci.yml` → `<repo>/.github/workflows/ci.yml`.
2. Push → открой Actions tab → smoke-test.
3. После первого зелёного: Settings → Branches → Branch protection: required `lint`, `test`.
4. Status badge:
   ```md
   ![CI](https://github.com/USER/REPO/actions/workflows/ci.yml/badge.svg)
   ```
