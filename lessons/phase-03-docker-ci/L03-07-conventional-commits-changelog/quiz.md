# Quiz — L03-07 Conventional commits

> Confidence до: __ / 5

> [!question] 1. Зачем Conventional Commits?
> [!success]- Ответ
> Parse-able commit history → автоматический CHANGELOG, автоматический semver bump, автоматические releases. Один раз дисциплина — потом инструменты делают за тебя.

> [!question] 2. `feat:` vs `fix:` — semver?
> [!success]- Ответ
> feat → minor bump (1.2.0 → 1.3.0). fix → patch (1.2.0 → 1.2.1). Backward-compatible оба.

> [!question] 3. Как обозначить BREAKING change?
> [!success]- Ответ
> Либо `feat!:` (восклицательный знак после type), либо `BREAKING CHANGE: ...` в footer. Оба → major bump (1.2.0 → 2.0.0).

> [!question] 4. release-please — что делает?
> [!success]- Ответ
> Watch-ит main branch, каждый conventional commit парсит. Когда накопилось — открывает release PR с CHANGELOG и version bump. Merge → git tag и GitHub release.

> [!question] 5. `chore:` vs `refactor:` — разница?
> [!success]- Ответ
> chore: build/deps/config (depUpdate, lockfile, ci tweak). refactor: код, не меняющий поведение (extract function, rename). Оба не bump-ят semver.

> [!question] 6. Что НЕ нужно в commit message?
> [!success]- Ответ
> «WIP», «final fix», «trying again». Использования в commit message сократят history. Конкретные сообщения, type-prefix, описание ЧТО и почему.

> Confidence после: __ / 5
