# Quiz — L00-06 Secrets, .env, .gitignore

> Confidence до: __ После: __

> [!question] 1. Чем отличается `.env` от `.env.example`?
> [!success]- Ответ
> `.env` — реальные значения, **никогда** не коммитится (в `.gitignore`). `.env.example` — список ключей с фейковыми значениями, коммитится как документация переменных окружения.

> [!question] 2. Какие 4 уровня хранения секретов?
> [!success]- Ответ
> 1) `.env` локально, 2) CI secrets (GitHub Actions secrets), 3) Cloud Secrets Manager (AWS SSM/Secrets Manager), 4) KMS-encrypted at rest. Поднимаешься по уровню по мере серьёзности окружения.

> [!question] 3. Что такое gitleaks?
> [!success]- Ответ
> Сканер diff'а на паттерны секретов (AWS keys, GitHub tokens, JWT, private keys). Обычно ставится как pre-commit hook, отклоняет коммиты с найденными секретами.

> [!question] 4. Закоммитил публично AWS access key. Первое действие?
> [!success]- Ответ
> **Ротация ключа в AWS console**, не чистка git. Бот за минуты заберёт ключ. После ротации — чисти историю и force-push.

> [!question] 5. Почему «удалю секрет новым коммитом» — недостаточно?
> [!success]- Ответ
> Старая версия остаётся в истории git и в каждом локальном клоне. Любой человек с `git log -p` или `git checkout` найдёт. Нужен `git filter-repo` (или BFG) + force-push + ротация.

> [!question] 6. Что НЕ должно быть в `.gitignore`?
> [!success]- Ответ
> Файлы, которые специально хочется хранить в git: `pyproject.toml`, `Dockerfile`, `Makefile`, `dbt_project.yml`. Главная ошибка — заигнорить целый каталог `infra/` без исключений и потерять `terraform.tf` файлы.

> [!question] 7. Почему ключ `AKIAIOSFODNN7EXAMPLE` — особенный?
> [!success]- Ответ
> Это **публичный AWS demo-key**, который AWS публикует в документации. Полезен как тест: gitleaks должен ловить именно по паттерну `AKIA[A-Z0-9]{16}`, а не по конкретному значению.

> [!question] 8. Где в Python читать переменные окружения?
> [!success]- Ответ
> `os.environ.get("KEY", default)` или через [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) для строгой типизации. **Не** хардкодить в .py файле.

> [!question] 9. Можно ли коммитить `~/.aws/credentials`?
> [!success]- Ответ
> Категорически нет. Это IAM-credentials с правами на твой аккаунт. Файл должен жить в `~/.aws/`, не в репо. В `.gitignore` обычно строка `.aws/`.

> [!question] 10. Что важнее как первая мера — gitleaks или 2FA на GitHub?
> [!success]- Ответ
> 2FA. Gitleaks защищает только от твоей собственной ошибки. 2FA — от компрометации аккаунта. Делай оба, но если выбираешь одно — 2FA. Бонус: GitHub теперь требует 2FA для всех contributors популярных репо.
