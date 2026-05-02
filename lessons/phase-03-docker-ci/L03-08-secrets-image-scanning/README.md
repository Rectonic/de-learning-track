---
lesson_code: L03-08
phase: 3
order: 8
title: Secrets scanning, image scan
duration_hours: 1.5
prerequisites: [L03-04]
project: P12
artifacts: [gitleaks workflow, trivy workflow]
tags: [security, secrets, gitleaks, trivy, sast]
status: draft
last_reviewed: 2026-04-28
---

> [!info] Зачем этот урок
> Один забытый `.env` в commit-е → AWS keys в публичной истории → Crypto-mining за твой счёт за 3 часа. Один CVE в base image → admin RCE через web framework. Этот урок — два automated guard rail-а: gitleaks для secrets, trivy для CVE/SBOM.

## Outcomes
- Запускаешь gitleaks локально (pre-commit) и в CI (на full history).
- Запускаешь trivy на Docker image после build, fail на HIGH/CRITICAL.
- Понимаешь разницу: secret scanning vs image vulnerability scan.
- Знаешь, что делать если secret уже committed (rotate, не просто `git rm`).

## Prerequisites
- [[L03-04-github-actions-lint-test|L03-04]].
- [[L03-05-github-actions-build-push|L03-05]].

## Map к каркасу
- [[01_COURSE_MAP]] Phase 3.

## Концепт

> [!abstract] Mental model
> Security scanning = двухслойная защита.
> - **Pre-commit gitleaks**: блокирует commit с подозрением на secret. Local, мгновенно.
> - **CI gitleaks --redact full history**: вторая линия, ловит то, что pre-commit пропустил.
> - **Trivy на image**: выводит CVEs от base OS до Python deps. Fail на HIGH/CRITICAL.
> - **Dependabot**: поднимает PR на security updates автоматически.

### Если secret committed

`git rm` НЕ удаляет из истории — старые commit-ы видны через reflog.
1. **Rotate secret немедленно** (revoke, generate new).
2. Force-push с `git filter-repo` или BFG если репо не публичный (но ассуми что secret leaked).
3. Уведомь команду.

Lesson: **никогда не считай rm файла достаточным**.

### Trivy severity gates

```yaml
severity: CRITICAL,HIGH
exit-code: 1
ignore-unfixed: true   # пропускать CVE без fix (нечего делать)
```

`ignore-unfixed: true` — частая практика чтобы не блокировать build на нерешаемых CVE.

## Шаги
1. `templates/security.yml` — workflow с gitleaks + trivy.
2. Push → CI стартует.
3. Залей тестовый AWS-key в файл (заведомо leaked, не настоящий) → gitleaks fails.
4. Trivy строит image и сканирует.

## Quiz
[[L03-08-secrets-image-scanning/quiz|Quiz]]

## Anki
[[L03-08-secrets-image-scanning/anki.csv|anki.csv]]

## External repos
[[L03-08-secrets-image-scanning/external-repos|external-repos.md]]

## Project artifact
В `retail-360-data-platform/.github/workflows/`: `security.yml`. README — секция Security: что сканится, как сообщать о vulns.

## Exit criteria
- [ ] gitleaks в pre-commit + CI.
- [ ] trivy на image после build, fail on HIGH/CRITICAL.
- [ ] Dependabot включён (`.github/dependabot.yml`).
- [ ] SECURITY.md с responsible disclosure.

## Spaced repetition
- D1: что делать если secret committed.
- D7: разница secret scan vs image scan.
- D30: на ревью CI — есть security workflow?
