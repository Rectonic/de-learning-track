# Quiz — L03-05 Build & push to GHCR

> Confidence до: __ / 5

> [!question] 1. GHCR — что это и почему default?
> [!success]- Ответ
> GitHub Container Registry (`ghcr.io/<user>/<repo>`). Бесплатно для public, integrated с GitHub auth (`GITHUB_TOKEN`), нет setup. Альтернативы: Docker Hub (rate limits), AWS ECR (платно).

> [!question] 2. Зачем несколько tags на один image?
> [!success]- Ответ
> `:main`/`:latest` — текущая версия (mutable). `:sha-a1b2c3d` — immutable, для rollback. `:v1.2.3` — release. Разные сценарии: dev pulls latest, prod pin-ит sha.

> [!question] 3. Зачем BuildKit GHA cache?
> [!success]- Ответ
> Без cache каждый CI build тратит 5-10 мин на pip install. С `cache-to: type=gha` слои кэшируются в GitHub Actions cache → секундный rebuild при unchanged deps.

> [!question] 4. `permissions: packages: write` — зачем?
> [!success]- Ответ
> GITHUB_TOKEN по умолчанию read-only для packages. Для push в GHCR нужно явно разрешить write. Внутри workflow.

> [!question] 5. Почему не `:latest` only?
> [!success]- Ответ
> `:latest` mutable — production pin'ит и через неделю не понимает что developing. Sha-tag в production обязательно: воспроизводимо.

> [!question] 6. Multi-platform build — когда нужен?
> [!success]- Ответ
> Если develop на M-series Mac (arm64), а production на Linux x86_64 (amd64). Build-push-action с `platforms: linux/amd64,linux/arm64` собирает оба, GHCR хранит manifest list.

> Confidence после: __ / 5
