---
lesson_code: L00-04
phase: 0
order: 4
title: Makefile / Justfile дисциплина
duration_hours: 1
prerequisites: [L00-02]
project: P0
artifacts:
  - корневой Makefile с up/seed/run/test/down/clean
  - .PHONY декларации, help target, единый интерфейс
  - justfile альтернатива в _shared
tags: [make, justfile, automation, dx]
status: ready
last_reviewed: 2026-04-27
---

> [!info] Зачем этот урок
> Каждый репозиторий, который требует «прочитать README, чтобы запустить», — это технический долг. Makefile (или Justfile) — это **публичный интерфейс репо для другого инженера и для тебя через 2 месяца**. Один target = одна осмысленная операция.

## Outcomes

После урока ты:
1. Пишешь Makefile с `.PHONY`, `help`, и единым набором targets, общим для всех проектов курса.
2. Понимаешь, **почему `make` появляется в каждом sandbox** этого vault — и как это связано с CI.
3. Знаешь, когда выбрать `just` вместо `make` (а когда — нет).
4. Не путаешь tab/space в Makefile (главная боль новичка).
5. Добавляешь self-documenting `make help` в свой проект.

## Prerequisites

- [[L00-02-python-env-and-pytest]] — нужен Python-проект, чтобы было что вызывать.
- Bash или Zsh.

## Map к каркасу

- [[01_COURSE_MAP]] → Phase 0, неделя 1, после Python.
- [[02_PROJECT_CATALOG]] → P0 baseline.
- [[06_WEEKLY_OPERATING_SYSTEM]] → раздел «Daily make-команды».

## Концепт

> [!abstract] Mental model
> Makefile — это **алиасы для сложных команд + декларация зависимостей между шагами**. В DE-проекте 90% случаев — это просто алиасы (`make up` = `docker compose up -d`). Оставшиеся 10% — реальные зависимости (`make test` зависит от `make seed`).

### Канонический набор targets

Каждый sandbox в этом курсе использует **тот же** интерфейс:

| Target | Что делает | Идемпотентность |
|---|---|---|
| `up` | Поднимает контейнеры | да |
| `down` | Останавливает, **сохраняя state** | да |
| `clean` | Удаляет state (volumes, files) | да |
| `seed` | Загружает sample data | должна быть |
| `run` | Запускает основной workflow (CLI/DAG/job) | желательно |
| `test` | Pytest или dbt test | да |
| `lint` | ruff + sqlfluff | да |
| `fmt` | autoformat (ruff format / black) | да |
| `help` | Печатает список targets с описаниями | да |

Это даёт **одну привычку на 99 уроков**: ты не учишь по новой. `make up && make seed && make test` работает везде.

### Почему НЕ скрипты в `bin/`

Можно жить и без Makefile, но:
1. Скрипт `bin/up.sh` не помнит, что для него нужно сначала `bin/seed.sh`. Make помнит — через зависимости.
2. Make работает на macOS и Linux из коробки, без зависимостей. Не надо ставить.
3. Самодокументирующийся `make help` парсит сам Makefile через grep по комментариям — никто не забудет обновить документацию.

### Make vs Just

| Признак | Make | Just |
|---|---|---|
| Установлен везде | ✅ | надо ставить (`brew install just`) |
| Tabs обязательны | ✅ (раздражает) | нет |
| Параметры targets | через переменные | нативные `just deploy env=prod` |
| Кросс-платформенно | ⚠️ BSD vs GNU | ✅ |
| Принят как стандарт в DE | ✅ | растёт |

**Эвристика:** делай Makefile в каждом проекте курса (стандарт индустрии), плюс держи Justfile в `_shared/` как альтернативу для своих pet-проектов.

### Самые частые ошибки

1. **Tab вместо 4 пробелов в команде target** → `Makefile:N: *** missing separator. Stop.` Lesson learned: настрой редактор показывать whitespace.
2. **Забытый `.PHONY: up`** — make думает, что `up` это файл. Если файл `up` появится — target перестанет запускаться.
3. **Переменные через `$VAR` вместо `$$VAR` в shell-комманде** → make подставит свою пустую переменную.
4. **Длинная цепочка через `&&` в одной строке** — нечитаемо. Лучше использовать `set -e` и сами шаги отдельно.

## Шаги

1. **Перейди в репо проекта** (созданное в L00-01):
   ```bash
   cd ~/projects/retail-360-data-platform
   ```
2. **Создай корневой `Makefile`** на основе шаблона `templates/Makefile`.
3. **Добавь `make help`** через self-documenting pattern (см. ниже).
4. **Прогонит** `make help` — увидишь все targets.
5. **Прогони** `make lint && make test` — должно пройти базовый Python-проект из L00-02.
6. Скопируй `templates/justfile` в `~/projects/retail-360-data-platform/justfile` как альтернативу. Запусти `just --list`.
7. Закоммить:
   ```bash
   git add Makefile justfile
   git commit -m "build: add Makefile and justfile with canonical targets"
   ```

### Self-documenting make help

```makefile
.PHONY: help
help:  ## Print this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'
```

Каждый target документируется через `## комментарий` в той же строке. `make help` парсит сам себя.

## Interactive scenario

> [!warning] Сценарий
> Тебе передают репо: 12 Python-скриптов, README на 30 строк с командами `python load.py --config dev.yaml` и т. д. На вопрос «как запустить?» автор отвечает: «Ну, посмотри README, всё там».
>
> Ты — новый инженер. Что ты сделаешь первой задачей и почему?

> [!success]- Разбор
> **Не открывай скрипты, не дебагай.** Первая задача — переложить README-команды в Makefile с тем же интерфейсом `up/seed/run/test`. Это даёт:
> 1. Воспроизводимость: ты или коллега запустит проект через 6 месяцев и не будет искать команды.
> 2. CI готов: GitHub Actions ниже зовёт `make test`, а не дублирует команды.
> 3. Documentation as code: `make help` всегда актуален.
>
> Это «refactoring of operations» — невидимая работа, которая экономит часы каждой неделе.

## AI prompts

> [!example] Senior code review
> «Вот мой Makefile [...]. Проведи review с позиции senior DE. На что обращать внимание: 1) есть ли .PHONY для всех нон-файл targets, 2) идемпотентность каждого target, 3) self-documenting help, 4) можно ли упростить через переменные. Структура: что хорошо / что критично / что nice-to-have.»

> [!example] Translate to just
> «Переведи мой GNU Make Makefile в just-эквивалент. Сохрани имена targets и их семантику. Покажи мне, где в just код стал читаемее, а где — сложнее.»

## Quiz

См. [[quiz|quiz.md]].

## Anki

См. [[anki|anki.csv]]. 6 карточек: .PHONY, tab vs space, idempotency, help-pattern, make vs just, common pitfalls.

## External repos

См. [[external-repos|external-repos.md]].

## Project artifact

```
retail-360-data-platform/
  Makefile           # корневой, проксирует в подпроекты
  justfile           # альтернатива
  README.md          # ссылается на `make help` вместо длинного списка команд
```

## Exit criteria

- [ ] `make help` печатает aligned-список targets с описаниями.
- [ ] `make up && make down` — идемпотентны (можно повторить — не упадут).
- [ ] Понимаешь, **почему `.PHONY` важна**, можешь объяснить за 30 секунд.
- [ ] Закоммичен Makefile в репо проекта.

## Spaced repetition

- **D1:** добавь target `make ci` который вызывает `lint && test` — проверь, что цепочка работает.
- **D7:** возьми любой open-source DE-проект из `external-repos/CATALOG.md`, посмотри его Makefile, что нового.
- **D30:** напиши свой Makefile с нуля для бытовой задачи (например, бэкап фоток в S3) — без копирования из проекта.
