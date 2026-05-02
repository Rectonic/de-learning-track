# External repos — L03-08

## Secret scanning
1. **[gitleaks/gitleaks](https://github.com/gitleaks/gitleaks)** — secret scanner, есть pre-commit и Action.
2. **[trufflesecurity/trufflehog](https://github.com/trufflesecurity/trufflehog)** — альтернатива gitleaks с verification (проверяет, действующий ли secret).

## Image scanning
3. **[aquasecurity/trivy](https://github.com/aquasecurity/trivy)** — image + filesystem + IaC scanner. **Default.**
4. **[aquasecurity/trivy-action](https://github.com/aquasecurity/trivy-action)** — официальный action.
5. **[anchore/grype](https://github.com/anchore/grype)** — альтернатива trivy.

## Supply chain
6. **[ossf/scorecard](https://github.com/ossf/scorecard)** — оценка security posture репо.
7. **[GitHub — dependabot config](https://docs.github.com/en/code-security/dependabot)** — official docs.

## Дополнительно
- [OWASP — Secret Detection](https://owasp.org/www-community/vulnerabilities/Hardcoding_credentials).
