# Sandbox — L03-01 Dockerfile

## Файлы
- `templates/Dockerfile` — multi-stage Python ingestion image.
- `templates/.dockerignore` — что не тащить в context.

## Запуск
```bash
# Подготовь dummy src/ и pyproject.toml для теста, или используй retail-360-data-platform
DOCKER_BUILDKIT=1 docker build -t retail360:dev .
docker images retail360
docker run --rm retail360:dev --help

# Анализ
docker history retail360:dev
docker scout cves retail360:dev    # или: trivy image retail360:dev
```
