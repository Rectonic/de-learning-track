# Sandbox — L03-06 Pre-commit

## Файлы
- `templates/.pre-commit-config.yaml` — basic + ruff + sqlfluff + hadolint.

## Setup
```bash
pip install pre-commit
cp templates/.pre-commit-config.yaml ../../../<repo>/

cd <repo>
pre-commit install
pre-commit run --all-files
```

## CI fallback
Добавь в `.github/workflows/ci.yml` рядом с lint job:
```yaml
- uses: pre-commit/action@v3.0.1
```
