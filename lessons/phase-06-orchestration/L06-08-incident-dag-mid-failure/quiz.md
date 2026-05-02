# Quiz — L06-08 Incident drill

> Confidence до: __ / 5

> [!question] 1. Какие 5 фаз incident protocol?
> [!success]- Ответ
> Contain → Diagnose → Mitigate → Recover → Postmortem. Containment первый, не диагностика. Сначала остановить кровотечение.

> [!question] 2. Что значит "containment" в DE-инциденте?
> [!success]- Ответ
> Pause downstream/upstream чтобы инцидент не разъехался. Не лечить, не диагностировать. Защитить дашборды/потребителей от stale/wrong данных. Только потом думать.

> [!question] 3. Где в Airflow UI искать первое после failed alert'а?
> [!success]- Ответ
> Graph view (визуально что failed/upstream_failed). Затем click failed task → Logs (stack trace) и Rendered Template (что именно подставилось в {{ ds }}). XCom для inter-task значений.

> [!question] 4. Postmortem — что должно быть, чего не должно?
> [!success]- Ответ
> Должно: timeline UTC, root cause (5 whys), impact, action items с owner+deadline. Не должно: blame на людей, обтекаемые "учтём в будущем", тон обвинения.

> [!question] 5. Минимум типов action items в postmortem'е?
> [!success]- Ответ
> Один **prevention** (тест/защита от повторения), один **detection** (быстрее заметить в следующий раз), один **recovery** (быстрее восстановить). Каждый — конкретный ticket.

> [!question] 6. Mitigate vs Recover — разница?
> [!success]- Ответ
> Mitigate = вернуть пользователей в рабочее состояние (quick fix, hot patch, rollback). Recover = восстановить данные (backfill, ресет, валидация). Mitigate раньше — пользователи важнее красоты.

> Confidence после: __ / 5
