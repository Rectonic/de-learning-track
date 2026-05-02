---
lesson_code: L03-05
phase: 3
order: 5
title: GitHub Actions — build & push image (GHCR)
duration_hours: 1.5
prerequisites: [L03-04]
project: P12
artifacts: [build-image.yml, GHCR images tagged main + sha + tag]
tags: [github-actions, docker, ghcr, image-tags]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> CI без image build = пишешь Dockerfile, никто его не проверяет. Production setup: на каждый push в main билдится image и пушится в GHCR (бесплатно для public). Tag по semver и git sha — для traceability.

## Outcomes
- Используешь `docker/build-push-action` для multi-platform image build.
- Логинишься в GHCR через `GITHUB_TOKEN` (встроенный, без secrets).
- Тегаешь image: `latest`, `main`, `sha-<short>`, `v1.2.3`.
- Используешь BuildKit cache между runs (`type=gha`).
- Verify image после push.

## Prerequisites
- [[L03-04-github-actions-lint-test|L03-04]].
- [[L03-01-dockerfile-best-practices|L03-01]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 3.

## Концепт

> [!abstract] Mental model
> CI build pipeline = три шага: (1) auth в registry, (2) build image c context cache, (3) push с правильными tags. GitHub Actions предоставляет всё бесплатно для public репо. GHCR (`ghcr.io/USER/REPO`) — бесплатное registry для GitHub-проектов.

### Image tagging strategy

Один image — несколько tags:
- `:latest` — последний main build (но осторожно, mutable).
- `:main` — то же что latest, явнее.
- `:sha-a1b2c3d` — git sha, immutable, для precise rollback.
- `:v1.2.3` — semver tag из git tag, для releases.

### docker/metadata-action

Автоматически генерирует tag list:
```yaml
- uses: docker/metadata-action@v5
  id: meta
  with:
    images: ghcr.io/${{ github.repository }}
    tags: |
      type=ref,event=branch
      type=ref,event=tag
      type=sha,prefix=sha-
```

### BuildKit GHA cache

```yaml
cache-from: type=gha
cache-to: type=gha,mode=max
```

Слои кэшируются в GitHub Actions cache → второй build за секунды.

## Шаги
1. `templates/build-image.yml` — workflow.
2. Push → Actions tab → видишь build.
3. `ghcr.io/<user>/<repo>:main` — pull проверь.
4. Cut a git tag `v0.1.0` → новый run автоматически tag-ит image.

## Quiz
[[L03-05-github-actions-build-push/quiz|Quiz]]

## Anki
[[L03-05-github-actions-build-push/anki.csv|anki.csv]]

## External repos
[[L03-05-github-actions-build-push/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/.github/workflows/`: `build-image.yml`. Image публикуется в `ghcr.io/<user>/retail-360-data-platform`.

## Exit criteria
- [ ] На push в main image появляется в GHCR.
- [ ] Tags: `main`, `sha-<short>`.
- [ ] На git tag `v*` — image получает tag версии.
- [ ] BuildKit cache работает (вторая итерация быстрее).

## Spaced repetition
- D7: tagging strategy.
- D30: на ревью CI — какие tags назначаются image.
