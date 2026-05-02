# Quiz — L03-08 Security scanning

> Confidence до: __ / 5

> [!question] 1. Secret в commit — `git rm` достаточно?
> [!success]- Ответ
> Нет. История остаётся, secret виден через reflog/old branches/forks. Действия: (1) ROTATE secret немедленно; (2) при необходимости git filter-repo / BFG; (3) уведомить команду.

> [!question] 2. Pre-commit gitleaks vs CI gitleaks — оба зачем?
> [!success]- Ответ
> Pre-commit ловит local перед push (быстрая обратная связь). CI на full history ловит то, что pre-commit пропустил (например, разработчик не установил pre-commit). Обе линии нужны.

> [!question] 3. Trivy ignore-unfixed: true — что значит?
> [!success]- Ответ
> Пропускать CVE, для которых fix ещё не выпущен. Иначе build блокируется на нерешаемом — ты ничего не можешь сделать. Когда fix появится — попадёт в scope.

> [!question] 4. SAST vs DAST — отличие?
> [!success]- Ответ
> SAST: статический анализ кода (gitleaks, ruff security rules). DAST: запуск приложения и зондирование извне. Для DE pipeline — SAST + image scan, DAST редко применим.

> [!question] 5. Dependabot — что это?
> [!success]- Ответ
> GitHub auto-PR bot, поднимает PR на security/version updates dependencies. `.github/dependabot.yml` конфигурирует frequency и scope.

> [!question] 6. SECURITY.md — что туда?
> [!success]- Ответ
> Responsible disclosure: куда сообщать о vulns (email/security advisory), supported versions, response time. Public repo обязан.

> Confidence после: __ / 5
