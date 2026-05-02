# Sandbox — L03-08 Security scanning

## Файлы
- `templates/security.yml` — gitleaks + trivy-image + trivy-fs.
- `templates/dependabot.yml` — config для weekly updates.

## Setup
1. `cp templates/security.yml <repo>/.github/workflows/`.
2. `cp templates/dependabot.yml <repo>/.github/`.
3. Push → проверь Actions tab.

## Local dry-run
```bash
# Gitleaks
docker run --rm -v $(pwd):/path zricethezav/gitleaks:latest detect --source=/path --redact

# Trivy image
docker build -t retail360:scan .
trivy image --severity HIGH,CRITICAL retail360:scan
```
