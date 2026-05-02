# Sandbox — L03-02 docker compose

## Файлы
- `templates/compose.yml` — Postgres + MinIO + app.
- `templates/compose.override.yml.example` — local-only.

## Запуск
```bash
cd templates/

docker compose up -d
docker compose ps               # все healthy?
docker compose logs -f app

# Postgres ping
docker compose exec postgres psql -U retail360 -c "select version();"

# MinIO web UI
open http://localhost:9001  # creds: minio / minio12345

# Cleanup
docker compose down       # сохраняет volumes
docker compose down -v    # wipe everything
```
