# Quiz — L03-04 GitHub Actions

> Confidence до: __ / 5

> [!question] 1. push trigger vs pull_request trigger?
> [!success]- Ответ
> push — на каждый commit в указанные branches. pull_request — при открытии/обновлении PR. PR-runs гоняются в контексте merged state, а не raw branch. Часто нужны оба.

> [!question] 2. Зачем pin actions версии?
> [!success]- Ответ
> `@main` или `@latest` = supply chain risk: автор action может изменить behavior. Pin: `@v4` minimum, лучше sha digest. Dependabot обновляет.

> [!question] 3. Pip cache — зачем и как?
> [!success]- Ответ
> Без cache каждый run скачивает все зависимости заново (~1-2 минуты). С `cache: pip` — переиспользует уже скачанное. Cache ключ привязан к hash requirements.txt.

> [!success]- 

> [!question] 4. Branch protection — что даёт?
> [!success]- Ответ
> Требует passing CI перед merge в main. Без неё CI косметический — можно мерджить и красное. Включай ОБЯЗАТЕЛЬНО после первого зелёного run.

> [!question] 5. lint и test — один job или два?
> [!success]- Ответ
> Два — параллельно бегут (~быстрее). Lint падает на стиле — это не блокирует test. Если объединить в один job, test зависит от успеха lint.

> [!question] 6. workflow_dispatch — что это?
> [!success]- Ответ
> Trigger для manual run кнопкой в UI. Полезно для maintenance jobs (cleanup, manual deploy). Можно передавать input parameters.

> Confidence после: __ / 5
