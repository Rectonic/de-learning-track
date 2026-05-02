# Quiz — L03-06 Pre-commit

> Confidence до: __ / 5

> [!question] 1. Pre-commit vs git hook руками?
> [!success]- Ответ
> Git hook руками — каждый разработчик пишет свой, версии разъезжаются. Pre-commit framework: один YAML конфиг → `pre-commit install` → автоматически isolated env per hook, pinned versions.

> [!question] 2. Зачем CI fallback `pre-commit/action`?
> [!success]- Ответ
> Если разработчик забыл `pre-commit install` — изменения попадают на review без проверки. CI fallback ловит, PR красный → автор фиксит.

> [!question] 3. Hook auto-fix остановил commit. Что дальше?
> [!success]- Ответ
> Auto-fix изменил файлы, но не stage-нул их. `git status` → `git add <changed>` → `git commit` снова. Hook должен пройти.

> [!question] 4. `pre-commit autoupdate` — что делает?
> [!success]- Ответ
> Обновляет `rev:` в .pre-commit-config.yaml до latest для каждого hook. Запускай редко (раз в месяц), commit как отдельное изменение.

> [!question] 5. Зачем ruff и ruff-format в одном конфиге?
> [!success]- Ответ
> ruff (lint) — проверки правил: unused imports, sorting и тд. ruff-format — форматирование. Оба — из одного binary, идут одновременно.

> [!question] 6. sqlfluff — для чего?
> [!success]- Ответ
> Линтер и formatter для SQL. Поддерживает Postgres, Snowflake, BigQuery dialects. Аналог ruff для SQL.

> Confidence после: __ / 5
