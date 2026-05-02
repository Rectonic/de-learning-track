---
lesson_code: L11-05
type: quiz
---

# Quiz — L11-05

> Confidence до: ___/5. После прохождения — ___/5. Ошибки → `anki.csv` + `80_Gap Log`.

> [!question] 1. Почему первые 30 секунд demo называются "Hook" и что в них должно быть?
> Ответ через рефлексию.

> [!success]- Ответ
> Hook — momentum захват: за 30 сек слушатель решает "интересно ли мне дальше слушать". Хороший hook содержит: (1) one-line system summary ("Retail 360, 5 sources, $2300/мес, 99.5% freshness"), (2) что покажете ("live walk от webhook до dashboard"), (3) measurable outcome. Плохой hook: "меня зовут", "я учился 18 месяцев". Cold-open structure: state the system, state what you'll show, then immediately show.

> [!question] 2. На interviewer вопрос "не помню точный синтаксис Athena partition projection" — какой ответ правильный?
> Сравните: "не знаю" vs "думаю что..." vs "сейчас вспомню" vs calibrated confidence.

> [!success]- Ответ
> Calibrated confidence: "Не помню точный синтаксис. Подход: docs lookup за 2 мин или test query на small dataset. В моём ADR-0011 это work-as-designed feature, не critical в production". Это показывает: (1) честность вместо halu, (2) recovery strategy (как бы вы решили), (3) контекст почему это не блокирует. "Не знаю" без context — плохо. "Думаю что..." с guess — ещё хуже (вы можете дать неправильный ответ confidently). "Сейчас вспомню" — стресс, тишина, fail.

> [!question] 3. Defense на 30 минут: какая структура времени для 5 ADRs?
> ADR-0010..0014. Каждому сколько секунд? Что input/output на каждом ADR?

> [!success]- Ответ
> 5 ADRs × 2 минуты = 10 минут (Phase 3). На каждый ADR: Context (30s "проблема: X"), Decision (15s "выбрали Y"), Why not alternatives (45s "Delta — vendor lock; Hudi — operational"), Trigger to revisit (30s "если bytes/query > 1GB на 90% queries — revisit"). Если interviewer прерывает — задержись на conversation, но track time. Жёсткий упор на trade-offs, не на implementation детали.

> [!question] 4. Recording rubric weight: что важнее — clarity, architecture rigor или live demo works?
> Защита асинхронная (recorded). Какие 2 критерия максимально влияют на оценку?

> [!success]- Ответ
> **Architecture rigor (25%) + Defense quality (20%) = 45%** — это core. Это то что отличает senior от mid. Clarity (20%) важна но если структура неправильная — ясная речь не спасёт. Live demo works (15%) — desirable но recordable backup допустимо. Cost/security/quality coverage (15%). Time discipline (5%) — least important. Вывод: тренируйтесь на defense quality в первую очередь, не на полировку voice-over.

> [!question] 5. На какой день из 4-week practice schedule запускать full demo на чистой машине?
> Week 1, 2, 3 или 4? Зачем именно тогда?

> [!success]- Ответ
> Week 4. Раньше — muscle memory от dev-окружения, что-то "работает у меня" без чёткого reproducible setup. На clean machine: clean shell, freshly cloned repo, никаких aliases, никаких env vars из `~/.zshrc`. Это то что real interviewer видит. Если на week 4 demo упадёт — у вас неделя на починку перед real interview. Tip: используйте Docker container или Codespaces для reproducible base.

> [!question] 6. Q&A bank категории: Architecture(10) / Cost(5) / Security(5) / Quality(5) / Reliability(5) = 30. Какая категория under-covered и почему?
> Подумайте про FAANG-level senior interviews.

> [!success]- Ответ
> **Reliability** (только 5) — under-covered относительно реального senior interview. Real prompts включают: blast radius, AZ failure, region failure, RTO/RPO, idempotency proof, dead-letter strategy, exactly-once semantics, schema evolution backward compatibility, consumer lag SLO, replay scenario. Должно быть 8-10 reliability вопросов. Architecture вопросы (10) — overcovered: они часто one-liner ответы. Лучшая practice: после первой mock — расширь reliability bank до 10, urok bonus.
