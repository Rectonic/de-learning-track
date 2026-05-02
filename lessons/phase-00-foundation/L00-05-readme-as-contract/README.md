---
lesson_code: L00-05
phase: 0
order: 5
title: README как контракт
duration_hours: 1
prerequisites: [L00-01]
project: P0
artifacts:
  - README.md по 7-секционному шаблону
  - badges (CI, license, python version)
  - "Quick start" в 5 команд
  - "Architecture" с одной диаграммой
tags: [readme, documentation, dx, contract]
status: ready
last_reviewed: 2026-04-27
---

> [!info] Зачем этот урок
> README — это **первая страница оффера** твоего репо. Если её плохо написать, никакая красивая архитектура внутри уже не поможет. В DE-командах README часто читают: новые инженеры (за 5 минут), CTO (за 30 секунд), будущий ты (через 6 месяцев).

## Outcomes

После урока ты:
1. Используешь 7-секционный шаблон README, который годен и для pet, и для production.
2. Пишешь Quick Start, который **запускается с нуля за 5 команд**.
3. Добавляешь badges (CI, license, version) — без украшательств, только по делу.
4. Включаешь архитектурную диаграмму (PNG/Excalidraw) рядом с описанием.
5. Понимаешь, **чем README отличается от документации в /docs** и от ADR.

## Prerequisites

- [[L00-01-git-as-engineering-tool]] — у тебя есть `retail-360-data-platform` репо.

## Map к каркасу

- [[01_COURSE_MAP]] → Phase 0, неделя 1.
- [[02_PROJECT_CATALOG]] → P0 baseline.
- [[05_RESOURCE_MAP]] → раздел «Standards».

## Концепт

> [!abstract] Mental model
> README — это **контракт между репо и его читателем**: «вот что я делаю, вот как меня запустить, вот куда копать дальше». Хороший README отвечает на 4 вопроса в первых 30 секундах: что это / для кого / как запустить / куда смотреть дальше.

### 7 секций (в этом порядке)

1. **Title + 1-line tagline + badges.** «Retail 360 — данные для аналитиков и маркетинга в одном месте.» Не «my-cool-data-project».
2. **Why this exists.** 2–3 предложения: какую проблему решает, для кого. Если не можешь ответить — пиши после кода.
3. **Quick start.** 5 команд copy-paste, выполняются за <10 минут. Ссылается на `make help`.
4. **Architecture / How it works.** Одна диаграмма (Excalidraw/Mermaid/PNG) + 200 слов «жизненный цикл данных».
5. **Project structure.** Дерево папок с одной строкой на каждую — что внутри.
6. **Operations.** Ссылки на runbooks, on-call, dashboards. (В Phase 0 — пока заглушка.)
7. **Contributing / Decisions.** Ссылка на ADR (`docs/decisions/`), conventional commits, как пушить.

### Что НЕ должно быть в README

- **Полная инструкция по установке Python и Docker.** Это в onboarding-доке, а не в README.
- **История проекта.** В CHANGELOG.md.
- **Roadmap на год.** В Issues или RFC.
- **TODO-список разработчика.** Это в задачнике.
- **Длинные аргументы про выбор технологий.** Это в ADR.

### Badges — минимальный набор

```markdown
![CI](https://github.com/USER/REPO/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![License](https://img.shields.io/badge/license-MIT-green)
```

Не надо: «build passing» × 5, code coverage без реального покрытия, contributors-graph, stargazers-count. Это decoration, не информация.

### Архитектурная диаграмма

В Phase 0 — простой Mermaid:

```mermaid
flowchart LR
  api[(External APIs)] --> ing[Ingestion CLI] --> raw[Raw Parquet on MinIO]
  raw --> dbt[dbt warehouse]
  dbt --> bi[BI / dashboards]
  ing --> pg[(Postgres OLTP)]
```

В Phase 11 (capstone) — Excalidraw с полным end-to-end. Пока — простота.

## Шаги

1. **Скопируй** `templates/README.md` в корень `retail-360-data-platform`.
2. **Заполни** 7 секций для своего проекта (можно на 70% — потом отполируешь).
3. **Сохрани** диаграмму как Mermaid-блок прямо в README (Obsidian и GitHub оба рендерят).
4. **Прогон** `cat README.md | wc -l` — целевая длина: 80–200 строк. Больше — режь в `/docs`.
5. **Read-aloud test:** прочитай README вслух за 90 секунд. Если не вместился — режь.
6. **Закоммить:**
   ```bash
   git add README.md
   git commit -m "docs(readme): add canonical 7-section README"
   ```

## Interactive scenario

> [!warning] Сценарий
> Ты пришёл в новую команду. На onboarding тебе дают ссылку на `acme/data-platform`. README состоит из:
> - Длинной истории «когда мы основали проект, было сложное время...»
> - 80 строк команд установки на macOS / Ubuntu / Windows.
> - Списка 47 контрибьюторов.
> - Roadmap на 18 месяцев.
>
> Что в этом README **отсутствует**, и что бы ты предложил починить первым?

> [!success]- Разбор
> Отсутствует ровно то, что нужно новому инженеру: **что проект делает, как запустить локально, куда смотреть дальше.** Лечится PR-ом, который перепишет README по 7-секционному шаблону. История идёт в CHANGELOG, инструкции по установке — в onboarding-doc, контрибьюторы — авто-генерация GitHub. Это «refactoring docs», и он окупается каждой неделей on-boarding.

## AI prompts

> [!example] README review
> «Вот мой README.md [...]. Проверь его как новый инженер, который никогда не видел проект. Ответь на 4 вопроса: 1) что делает проект (за 30 секунд), 2) как запустить (есть ли все команды), 3) понятна ли архитектура из README, 4) куда копать дальше. Назови 3 самые большие дыры.»

> [!example] Compress
> «Вот мой README.md [...]. Сократи в 2 раза, сохранив ВСЕ 7 секций. Длинные параграфы переведи в bullet-list. Уровень сложности — для DE с 6-месячным опытом, не объясняй базу.»

## Quiz

См. [[quiz|quiz.md]].

## Anki

См. [[anki|anki.csv]]. 6 карточек: 7 секций, что НЕ в README, badges-минимум, mental-model, Quick Start критерий.

## External repos

См. [[external-repos|external-repos.md]] — 4 примера хороших README в DE-репо.

## Project artifact

```
retail-360-data-platform/
  README.md                   # обновлён до 7 секций
  docs/architecture/v0.png    # экспорт из Excalidraw
```

## Exit criteria

- [ ] README содержит все 7 секций, Quick Start запускается с нуля за <10 минут.
- [ ] Длина — 80–200 строк, нет «истории» и «roadmap на год».
- [ ] Архитектурная диаграмма (Mermaid или PNG) присутствует.
- [ ] Read-aloud за 90 секунд проходит.
- [ ] Закоммичен как `docs(readme): ...`.

## Spaced repetition

- **D1:** покажи README другу/коллеге, не объясняя проект. Спроси: «Что делает этот репо?» — должен ответить за 30 сек.
- **D7:** возьми любой DE-репо из `external-repos/CATALOG.md`, оцени их README по 7 пунктам, что украсть.
- **D30:** перечитай свой README, удали 30% текста — что осталось, и стало ли понятнее.
