# Sandbox — L03-07 Commits & changelog

## Файлы
- `templates/release-please.yml` — workflow.
- `templates/CONTRIBUTING.md` — rules для разработчиков.

## Setup
1. `cp templates/release-please.yml <repo>/.github/workflows/`.
2. `cp templates/CONTRIBUTING.md <repo>/`.
3. Push несколько `feat:` / `fix:` коммитов в main.
4. release-please откроет release PR с CHANGELOG.
