---
lesson_code: L00-06
phase: 0
order: 6
title: Secrets, .env, .gitignore — гигиена конфигурации
duration_hours: 1
prerequisites: [L00-01]
project: P0
artifacts:
  - .env.example в корне
  - .gitignore с Python / DE-friendly набором
  - pre-commit hook на gitleaks
  - policy «никаких секретов в коде»
tags: [security, secrets, gitignore, gitleaks, dx]
status: ready
last_reviewed: 2026-04-27
---

> [!info] Зачем этот урок
> Самая частая инженерная катастрофа аналитика, переходящего в DE — закоммитить ключ в Git. Один публичный коммит в open-source репо с AWS access key стоит реальных $50-500k за ночь (бот-фермы майнят). Гигиена конфигурации — не теория, это **обязательная страховка**.

## Outcomes

После урока ты:
1. Никогда не пишешь secret прямо в коде. Ключи живут в `.env`, в коде — `os.environ["..."]`.
2. Имеешь `.gitignore`, защищающий от случайного коммита `.env`, креденшалов, кэшей.
3. Поднимаешь `pre-commit` hook с **gitleaks** — он блокирует коммит, если в diff видит ключ.
4. Различаешь 4 уровня хранения секретов: `.env` локально → CI secrets → AWS Secrets Manager → KMS-encrypted at rest.
5. Знаешь, что делать, **если уже закоммитил секрет** (и почему «удалю файл новым коммитом» — недостаточно).

## Prerequisites

- [[L00-01-git-as-engineering-tool]] — репо и понимание, что такое коммит.

## Map к каркасу

- [[01_COURSE_MAP]] → Phase 0, неделя 1, перед AWS Phase 09.
- [[03_REINFORCEMENT_SYSTEM]] → discrimination-карточки на «4 уровня хранения секретов».
- [[09_BACKLINK_HUB]] → security backbone.

## Концепт

> [!abstract] Mental model
> Секрет — это **любая строка, которая, утекая, даёт доступ к чему-то ценному**: API key, DB password, JWT secret, OAuth client_secret, S3 access key, даже DSN с встроенным паролем. Если ты сомневаешься, секрет это или нет — относись как к секрету.

### Иерархия хранения

| Уровень | Где живёт | Когда использовать |
|---|---|---|
| 1. `.env` локальный | твоя машина, в `.gitignore` | разработка, локальный тест |
| 2. CI secrets | GitHub Actions / GitLab vars | CI пайплайн (тесты, build) |
| 3. Cloud Secrets Manager | AWS Secrets Manager / SSM Parameter Store | прод, app в AWS читает на старте |
| 4. KMS-encrypted at rest | секрет в S3/RDS/EBS, расшифровывается KMS | когда нужна аудит-цепочка и rotation |

В Phase 9 ты пройдёшь 3 и 4 практически. Сейчас — фиксируем 1 и 2.

### `.env` и `.env.example`

- `.env` — **никогда** в git. В `.gitignore` строкой `.env`.
- `.env.example` — в git, но **с фейковыми значениями**. Это документация переменных, которые проект ждёт.
- В коде: `from dotenv import load_dotenv; load_dotenv()` или `os.environ.get("KEY")` после инициализации.

### .gitignore — DE-friendly минимум

```gitignore
# Python
__pycache__/
*.py[cod]
.pytest_cache/
.ruff_cache/
.mypy_cache/
.venv/
.env
*.egg-info/
dist/
build/

# DE artifacts
*.duckdb
*.duckdb.wal
data/
catalog/
spark-warehouse/
metastore_db/
derby.log
*.parquet           # обычно — да; иногда тестовые seeds коммитят, см. ADR
*.csv               # то же самое — в зависимости от проекта

# IDE
.idea/
.vscode/
*.swp
.DS_Store

# Secrets / credentials
.env
.env.local
.env.*.local
*.pem
*.key
credentials.json
service-account*.json
.aws/
```

### gitleaks — последняя линия обороны

`gitleaks` сканирует diff на паттерны секретов (AWS keys, GitHub tokens, JWT, private keys). Через pre-commit:

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.18.4
    hooks:
      - id: gitleaks
```

Установка:
```bash
brew install pre-commit gitleaks
pre-commit install
```

Теперь `git commit` запускает gitleaks. Найдёт секрет — **отклонит коммит**.

### Что делать, если уже закоммитил

**Самое важное:** считать ключ **скомпрометированным навсегда**.

1. **Немедленно ротировать** ключ в провайдере (AWS console / GitHub settings / Stripe dashboard).
2. **Удалить из истории** через `git filter-repo` (новый стандарт) или BFG Repo-Cleaner. Ключ остаётся в reflog/clone'ах — этого недостаточно.
3. **Force-push** на main (с предварительным согласованием с командой).
4. **Уведомить** owner репо или security-команду, если организационный repo.
5. **Нельзя** просто сделать новый коммит, удаляющий файл — старая версия осталась в истории и публичном клоне.

Cloudflare-уровень урока: твой ключ закоммитили публично 5 минут назад — он уже у бота. Ротировать без сожаления.

## Шаги

1. **Создай `.env.example`** в корне `retail-360-data-platform`:
   ```bash
   touch .env.example
   ```
   Заполни:
   ```
   POSTGRES_USER=retail360
   POSTGRES_PASSWORD=changeme
   POSTGRES_DB=retail360
   AWS_ACCESS_KEY_ID=replace-me
   AWS_SECRET_ACCESS_KEY=replace-me
   ```
2. **Скопируй** `.env.example` → `.env`, поставь реальные значения.
3. **Создай `.gitignore`** из шаблона `templates/.gitignore`. Убедись, что `.env` в нём.
4. **Установи pre-commit + gitleaks:**
   ```bash
   brew install pre-commit gitleaks
   ```
5. **Скопируй** `templates/.pre-commit-config.yaml` в корень.
6. **Активируй:**
   ```bash
   pre-commit install
   ```
7. **Тест-проверка:** добавь в любой Python-файл фейковый ключ:
   ```python
   AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"  # это реальный паттерн AWS demo-key
   ```
   Сделай `git add . && git commit -m "test"` — должно отклонить.
8. **Удали** фейковый ключ. Закоммить:
   ```bash
   git commit -am "chore(security): add gitignore, pre-commit gitleaks, .env.example"
   ```

## Interactive scenario

> [!warning] Сценарий
> Друг на учебном репо в публичный github закоммитил `.env` с реальным AWS access key 6 часов назад. Что делать **прямо сейчас**, в каком порядке?

> [!success]- Разбор
> 1. **Ротация ключа в AWS** — самое первое. Не сначала чисти git. Бот мог уже забрать ключ. Идёшь в IAM → Users → Security credentials → Deactivate / Delete access key.
> 2. **Создай новый ключ** для работы.
> 3. **Проверь биллинг и CloudTrail** — нет ли подозрительных вызовов от чужих регионов / EC2 spin-up.
> 4. **Удали из истории git** через `git filter-repo --path .env --invert-paths`.
> 5. **Force-push main** + уведоми коллабораторов рекунить клон.
> 6. **Поставь gitleaks** прямо сейчас, чтобы это не повторилось.
>
> Урок: «удалить файл новым коммитом» — НЕ исправление. Старая версия остаётся в истории и в каждом локальном клоне.

## AI prompts

> [!example] Audit my .gitignore
> «Вот мой `.gitignore` [...]. Я работаю над DE-проектом: Python + Docker + Spark + dbt + Airflow + AWS. Какие критичные паттерны я мог упустить, которые могут попасть в коммит и быть проблемой? Фокус на secrets, кэшах, артефактах сборки. Дай diff.»

> [!example] Threat model для секретов
> «Я храню AWS credentials в `~/.aws/credentials`, локальные DB-пароли в `.env`, GitHub tokens в `gh auth`. Опиши threat model: какие реалистичные сценарии компрометации (украденный ноутбук, malware, supply-chain через npm), и какие меры **уровня junior DE** я могу принять прямо сейчас (не ставя enterprise-vault).»

## Quiz

См. [[quiz|quiz.md]].

## Anki

См. [[anki|anki.csv]]. 8 карточек: 4 уровня хранения, .env vs .env.example, gitleaks, что делать при leak, .gitignore must-haves.

## External repos

См. [[external-repos|external-repos.md]].

## Project artifact

```
retail-360-data-platform/
  .env.example            # шаблон, в git
  .env                    # локально, в .gitignore
  .gitignore              # DE-friendly
  .pre-commit-config.yaml # gitleaks + ruff (потом)
  docs/decisions/0003-secrets-policy.md  # ADR-0003
```

## Exit criteria

- [ ] `.env` в `.gitignore`. `.env.example` в git. Они не путаются.
- [ ] `pre-commit run --all-files` зелёный.
- [ ] Тест с фейковым AWS-ключом отклоняет коммит.
- [ ] Понимаешь, **почему** «удалить файл новым коммитом» не лечит leak.
- [ ] ADR-0003 описывает policy.

## Spaced repetition

- **D1:** включи gitleaks pre-commit во всех своих локальных репо (ставь в global-config).
- **D7:** потести: попробуй закоммитить файл с `BEGIN PRIVATE KEY` — должно отклонить.
- **D30:** прочитай audit log своего GitHub за месяц (`Settings → Security log`) — что выглядит подозрительно. Это привычка, которая спасает.
