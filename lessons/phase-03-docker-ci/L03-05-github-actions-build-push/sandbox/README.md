# Sandbox — L03-05 Build & Push

## Файлы
- `templates/build-image.yml` — build + push в GHCR с кэшем и tagging strategy.

## Setup
1. Скопируй в `<repo>/.github/workflows/build-image.yml`.
2. Push в main → workflow стартует.
3. Проверь GHCR: `https://github.com/USER?tab=packages`.
4. Pull image:
   ```bash
   docker pull ghcr.io/USER/REPO:main
   docker pull ghcr.io/USER/REPO:sha-a1b2c3d
   ```
5. Cut release: `git tag v0.1.0 && git push --tags` → image получает `:v0.1.0`.
