# Quiz — L02-08 CLI с typer

> Confidence до: __ / 5

> [!question] 1. typer vs argparse — что выиграешь?
> [!success]- Ответ
> typer использует type hints → флаги типизированы автоматически. Меньше boilerplate, лучше IDE autocomplete, бесплатный help. argparse — для маленьких скриптов; typer — для pipeline tools.

> [!question] 2. CLI = API. Что это значит?
> [!success]- Ответ
> Каждый `--flag` — commitment перед cron/DAG/CI. Убрать его = breaking change. Документируй, продумывай назначение, не хардкодь скрытое поведение.

> [!success]- 

> [!question] 3. Какие exit codes использовать?
> [!success]- Ответ
> 0 success, 1 generic fail, 2 usage error (typer сам), >=3 domain-specific (5 = quarantine threshold, 6 = config). `raise typer.Exit(code=5)` — правильный способ.

> [!question] 4. Зачем `--dry-run`?
> [!success]- Ответ
> Для destructive команд: показать, что было бы сделано, без побочных эффектов. Спасает на 3 утра, когда нужно понять, что именно cron-job сейчас сделает.

> [!question] 5. CliRunner — что это и зачем?
> [!success]- Ответ
> Helper из click/typer для тестов: `runner.invoke(app, ["ingest", "orders", "--limit=5"])` → возвращает `Result` с exit_code, stdout, exception. Не запускает subprocess — быстро.

> [!question] 6. Как привязать `-v/--verbose` к logging?
> [!success]- Ответ
> `verbose: int = typer.Option(0, "-v", count=True)`. Уровни: 0=WARNING, 1=INFO, 2=DEBUG. В callback устанавливаешь root logger level из этого числа.

> Confidence после: __ / 5
