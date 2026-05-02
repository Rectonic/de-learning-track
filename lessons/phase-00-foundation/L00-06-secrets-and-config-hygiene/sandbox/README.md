# Sandbox — L00-06

## Что внутри

- `templates/.gitignore` — DE-friendly шаблон.
- `templates/.env.example` — стартовый набор переменных.
- `templates/.pre-commit-config.yaml` — gitleaks + ruff + sqlfluff (последние два понадобятся в L03-06).
- `exercises/01-trigger-gitleaks.md` — спровоцируй gitleaks на нескольких паттернах.
- `exercises/02-clean-history.md` — почисти leak из истории через git filter-repo.

## Как использовать

```bash
cp templates/.gitignore ~/projects/retail-360-data-platform/.gitignore
cp templates/.env.example ~/projects/retail-360-data-platform/.env.example
cp templates/.pre-commit-config.yaml ~/projects/retail-360-data-platform/.pre-commit-config.yaml
cd ~/projects/retail-360-data-platform
brew install pre-commit gitleaks
pre-commit install
```
