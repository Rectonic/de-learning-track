# Quiz — L05-09 dbt slim CI

> Confidence до: __ / 5

> [!question] 1. Slim CI — главная идея?
> [!success]- Ответ
> Build только models, изменённые в PR (+ их downstream). Через `state:modified+ --defer --state`. ×10 быстрее без потери coverage для changed.

> [!question] 2. `state:modified+` что значит?
> [!success]- Ответ
> Selector: nodes изменённые vs baseline manifest, плюс `+` (downstream dependents). Без `+` — только сам modified.

> [!question] 3. `--defer` что делает?
> [!success]- Ответ
> Для ref'd unchanged models использует production версию (по manifest). Не build их в PR. Saves time.

> [!question] 4. `--state` параметр?
> [!success]- Ответ
> Path к directory с baseline `manifest.json` (обычно от main/prod). dbt сравнивает current vs baseline для detecting modifications.

> [!question] 5. Откуда брать prod manifest в CI?
> [!success]- Ответ
> Production deploy workflow `actions/upload-artifact target/manifest.json`. PR CI restore через `actions/cache` или artifact download.

> [!question] 6. Macro change — почему slim CI miss-ит downstream?
> [!success]- Ответ
> `state:modified` сам macro = node, но не auto-includes models которые используют macro. dbt 1.7+ имеет `state:modified.macros`. Use both selectors.

> Confidence после: __ / 5
