---
lesson_code: L00-01
phase: 0
order: 1
title: Git как инженерный инструмент
duration_hours: 1.5
prerequisites: []
project: P0
artifacts:
  - retail-360-data-platform/.git
  - retail-360-data-platform/.gitignore
  - retail-360-data-platform/docs/adr/0001-repo-structure.md
tags: [git, foundation, retail-360, engineering-baseline]
status: draft
last_reviewed: 2026-04-27
---

# L00-01 — Git как инженерный инструмент

> [!info] Зачем этот урок
> Аналитики часто используют git как «загрузчик в облако». DE использует его как инженерный инструмент: атомарные коммиты, понятная история, быстрый rollback при инциденте, code review как форма обсуждения архитектуры. Без этого ни один из проектов P0–P13 не будет «нанимаемым».

## Outcomes

После урока ты можешь:
- объяснить, что такое **атомарный коммит** и почему `git log --oneline` за неделю должен читаться как changelog;
- инициализировать `retail-360-data-platform` с правильным `.gitignore` и первым ADR;
- провести `git rebase -i` на ветке (только локально), чтобы причесать 5 «разговорных» коммитов в 2 атомарных;
- защитить выбор ветвления (trunk-based vs gitflow) одним абзацем.

## Prerequisites

Нет.

## Map к каркасу

- Фаза: [[01_COURSE_MAP#Фаза 0]]
- Проект: [[02_PROJECT_CATALOG#P0 Engineering baseline]]
- Reinforcement: [[03_REINFORCEMENT_SYSTEM#Концепты]]

## Концепт

> [!abstract] Mental model
> Git — это **append-only лог решений**. Каждый коммит — атомарное «я подумал, я сделал X, потому что Y». Если коммит нельзя описать одним предложением — он слишком большой. Если описание начинается с «и ещё...» — он слишком разнородный.

Аналитик, ставший DE, чаще всего ломает три вещи:

1. **Коммитит «состояние», а не изменение.** Один коммит на 40 файлов с сообщением `update`. Ревьюер не может понять, какое решение принято.
2. **Не использует ветки.** Всё в `main`. Когда вечером прод сломался от несвязанного эксперимента, нет точки отката.
3. **Не пишет ADR (Architecture Decision Record).** Через месяц никто (включая автора) не помнит, почему выбрали Postgres, а не SQLite. Решение умирает в Slack-чате.

Этот урок ставит три привычки: атомарный коммит, ветка под одну задачу, ADR на каждое решение длиннее 30 минут раздумий.

### Trunk-based vs GitFlow для DE

- **Trunk-based** (короткие feature-ветки в `main`, релизы тегами): подходит для большинства DE-pipeline'ов, особенно когда CI быстрый.
- **GitFlow** (`develop`, `release/*`, `hotfix/*`): тяжелее. Имеет смысл только если у тебя несколько одновременно поддерживаемых версий пайплайна (редкий случай).

В курсе используем trunk-based. Ветка живёт ≤ 3 дней, мержится через PR с минимум 1 ревью.

### Conventional commits

Каждое сообщение коммита: `<type>(<scope>): <imperative subject>`.

- `feat(ingestion): add api retries with backoff`
- `fix(dbt): correct unique_key in fct_orders`
- `docs(adr): record decision to use DuckDB locally`
- `chore(ci): bump pytest to 8.x`
- `refactor(spark): extract aggregation to module`

`type` ∈ `feat | fix | docs | chore | refactor | test | perf | ci`.

`scope` — папка/модуль (`ingestion`, `dbt`, `airflow`, `infra`).

## Шаги

1. Открой `sandbox/` и прочитай `README.md`.
2. Запусти `make init` — создаст `retail-360-data-platform/` с инициализированным git, `.gitignore`, первым ADR.
3. Сделай 3 атомарных коммита по сценариям из `sandbox/scenarios/01-atomic.md`.
4. Сделай 5 «разговорных» коммитов (намеренно), затем `make rebase` — проведёт тебя через `git rebase -i` с `squash` и `reword`.
5. Прочитай `sandbox/scenarios/02-rollback.md` — симулируй сломанный pipeline и сделай `git revert`.

## Interactive scenario

> [!warning] Сценарий: ночной incident
> В 03:00 PagerDuty сообщает: dbt модель `fct_orders` падает с ошибкой `column "channel" not found`. На `main` за последние сутки — 12 коммитов с разными scope'ами. У тебя 15 минут до начала бизнес-часа в EMEA.

> [!success]- Разбор
> 1. `git log --oneline --since="24 hours ago" -- dbt/models/marts/fct_orders.sql` — какие коммиты трогали именно эту модель.
> 2. `git bisect start HEAD HEAD~12` + автоматический тест `dbt build --select fct_orders` находит виновника за 4 шага.
> 3. `git revert <hash>` — откат **с сохранением истории** (а не `reset --hard`, который перепишет историю и сломает чужие клоны).
> 4. ADR `0042-revert-channel-rename.md` фиксирует, **почему** вернули, чтобы не повторить.
>
> Ключевая привычка: коммиты атомарны → `bisect` работает → инцидент решается за 5 минут вместо 5 часов.

## AI prompts

> [!example] Socratic check (Claude)
> «Я только что прошёл урок по git как инженерному инструменту. Задай мне 5 вопросов по одному. Темы: атомарность коммита, разница `revert` vs `reset --hard`, conventional commits, когда trunk-based ломается, как ADR связан с git-историей. После каждого ответа оценивай 0–3 и не показывай правильный ответ, пока я не сдамся.»

> [!example] Senior code review (ChatGPT/Claude)
> Скопируй вывод `git log --oneline -20` своего проекта.
>
> «Сделай review этой git-истории как senior DE. Ищи: разнородные коммиты (мешают bisect), коммиты без scope, "WIP"/"fix"-сообщения без сути, отсутствие связи с тикетами/ADR. Дай чек-лист, что переделать в следующий раз.»

> [!example] NotebookLM
> Загрузи в NotebookLM: главу про git из *Software Engineering at Google* (https://abseil.io/resources/swe-book) + *Pro Git* book chapter 3 (https://git-scm.com/book/en/v2/Git-Branching-Branching-Workflows). Запрос: «Сравни trunk-based и GitFlow по 6 критериям из этих источников. Где они противоречат друг другу?»

## Quiz

См. [[quiz]].

## Anki

См. `anki.csv`. Deck: `DE::Phase00::git`.

## External repos

См. [[external-repos]].

## Project artifact

После урока в `retail-360-data-platform`:
- `.git/` инициализирован, `main` ветка.
- `.gitignore` (Python + Node + macOS + IDE).
- `docs/adr/0001-repo-structure.md` — выбор trunk-based + conventional commits.
- `README.md` (заглушка, расширим в L00-05).
- Минимум 3 коммита: `chore: init repository`, `chore: add .gitignore for python+macos`, `docs(adr): record trunk-based + conventional commits`.

## Exit criteria

- [ ] `git log --oneline` за этот урок читается как changelog (не более 1 предложения на коммит).
- [ ] Каждый коммит проходит формат `<type>(<scope>): <subject>`.
- [ ] Ты сделал хотя бы один `git rebase -i` локально (squash + reword).
- [ ] Ты сделал `git revert` без `--no-edit` и явно описал причину.
- [ ] ADR-0001 существует, в нём явно записан выбор «trunk-based + conventional commits» и **почему**.
- [ ] 5 Anki-карточек добавлены и прошли первый review.

## Spaced repetition

- **D1**: пройти quiz без подсказок.
- **D7**: на чужом репозитории (например, https://github.com/dbt-labs/jaffle_shop) сделать `git log --grep="fix"` и оценить дисциплину их сообщений.
- **D30**: применить `git bisect` на собственном проекте, чтобы найти, когда сломался конкретный тест.
