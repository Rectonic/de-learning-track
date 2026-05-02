# Quiz — L00-05 README как контракт

> Confidence до: __ После: __

> [!question] 1. Какие 4 вопроса README должен закрыть в первых 30 секундах?
> [!success]- Ответ
> Что это / для кого / как запустить / куда смотреть дальше.

> [!question] 2. 7 секций README в каноническом порядке.
> [!success]- Ответ
> 1) Title + tagline + badges, 2) Why this exists, 3) Quick start, 4) Architecture, 5) Project structure, 6) Operations, 7) Contributing / Decisions.

> [!question] 3. Что **не** должно жить в README?
> [!success]- Ответ
> История проекта (→ CHANGELOG), roadmap на год (→ Issues/RFC), полные инструкции по установке OS-зависимостей (→ onboarding-doc), TODO-список (→ задачник), длинные аргументы про выбор технологий (→ ADR).

> [!question] 4. Минимальный набор badges?
> [!success]- Ответ
> CI status, Python version, License. Всё. Не нужно coverage без реального покрытия и stargazers — это decoration.

> [!question] 5. Какой признак Quick Start «хороший»?
> [!success]- Ответ
> Запускается с нуля (clean machine) за <10 минут, ≤5 команд, ссылается на `make help` для остального.

> [!question] 6. Чем README отличается от ADR?
> [!success]- Ответ
> README — **контракт**: что делает проект и как запустить. ADR — **запись решения**: «мы выбрали Postgres вместо MySQL потому что …». README меняется при изменении интерфейса; ADR — append-only лог решений.

> [!question] 7. Read-aloud test — что это?
> [!success]- Ответ
> Прочитать README вслух за 90 секунд. Если не вмещаешься — есть лишний текст. Это быстрый санитарный check на длину и плотность.

> [!question] 8. Где должна жить архитектурная диаграмма для Phase 0?
> [!success]- Ответ
> Mermaid-блок прямо в README — рендерится и в GitHub, и в Obsidian, version-controlled, не нужны бинарные PNG. Excalidraw оставляем для сложных кросс-урочных диаграмм.

> [!question] 9. README на 600 строк — что с ним делать?
> [!success]- Ответ
> 80–200 строк — норма. 600 — точно лишнее: история, roadmap, длинные пояснения. Вынеси в `/docs/`, оставь в README ссылки.

> [!question] 10. Зачем README, если есть отдельные `/docs/`?
> [!success]- Ответ
> README — единственная вещь, которую **точно прочитают**. /docs/ читают только когда уже погружены. Нет README — нет on-boarding. Нет /docs/ — придётся писать длиннее.
