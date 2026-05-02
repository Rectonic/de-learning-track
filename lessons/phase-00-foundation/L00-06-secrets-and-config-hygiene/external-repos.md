# External repos — L00-06

1. **[gitleaks/gitleaks](https://github.com/gitleaks/gitleaks)** — сканер. Что читать: README + раздел `config` (custom rules), плюс [pre-commit hooks](https://github.com/gitleaks/gitleaks#pre-commit).
2. **[github/gitignore](https://github.com/github/gitignore)** — куратор шаблонов. Бери `Python.gitignore` + `Terraform.gitignore` + добавь свой DE-specific (Spark, dbt, DuckDB).
3. **[awslabs/git-secrets](https://github.com/awslabs/git-secrets)** — старший брат gitleaks от AWS Labs, фокус именно на AWS-credentials. Полезно как backup-сканер; некоторые компании ставят оба.
4. **[trufflesecurity/trufflehog](https://github.com/trufflesecurity/trufflehog)** — глубокий сканер: проверяет, что секрет реально валиден (делает вызов в провайдер). Тяжелее gitleaks, но катит для CI на крупных репо.
5. **[OWASP/CheatSheetSeries](https://github.com/OWASP/CheatSheetSeries)** — раздел `cheatsheets/Secrets_Management_Cheat_Sheet.md` — чек-лист уровня senior. Полезно прочитать целиком.
