---
lesson_code: L11-06
type: quiz
---

# Quiz — L11-06

> Confidence до: ___/5. После прохождения — ___/5. Ошибки → `anki.csv` + `80_Gap Log`.

> [!question] 1. STAR-format: какую часть кандидаты чаще всего proValify плохо?
> S, T, A или R?

> [!success]- Ответ
> **R (Result)** — слабее всего. 60% кандидатов finish history с "we shipped it" вместо measurable impact. Хорошие R: "$2k saved", "P95 latency dropped 40%", "incident MTTM reduced from 4h to 30min". Слабые R: "team was happier", "it went well", "we learned a lot". Без R interviewer не может сравнить вас с другими кандидатами — вы становитесь forgettable.

> [!question] 2. Behavioral round: почему "мы" хуже чем "я"?
> Объясни через перспективу interviewer.

> [!success]- Ответ
> Interviewer hires **тебя**, не команду. "Мы решили" не отвечает: "что **именно ты** сделал?". Senior сигнализируется через decisions, не через associations. Right pattern: "Команда обсуждала Iceberg vs Delta. **Я предложил** Iceberg на основе Athena cross-engine read. **Я писал** ADR + benchmarks. **Я defended** перед architect group". Хорошее правило: ≥80% sentences в Action section должны начинаться с "I".

> [!question] 3. SQL coding round: на какую первую вещь interviewer смотрит — speed или communication?
> И почему?

> [!success]- Ответ
> **Communication**. Speed only on rare failed candidates considered. Что interviewer оценивает за первые 90 секунд: (1) clarifying questions ("Какой schema у входной таблицы? Может быть NULL в этой column? Duplicates ok?"), (2) approach narration ("Я начну с window function ROW_NUMBER PARTITION BY user_id..."), (3) edge case mention before code ("Что если user не имеет orders? Empty result или error?"). Code typed silently = 1-of-2 candidates. Code with verbal hypothesis = 1-of-10. Hire-or-not часто decided до first SQL keyword.

> [!question] 4. HM round: что важнее — "я хочу учиться X" или "я приношу Y"?
> Pickуй один и объясни.

> [!success]- Ответ
> "Я приношу Y" значительно лучше. HM hire's senior DEs to **deliver value**, not to learn (для learning есть junior roles, courses, side projects). Senior signals: "Я приношу expertise в Spark optimization (case study X) + ADR-driven culture (5 ADRs в capstone) + lineage operationalization". "Я хочу учиться X" sounds: (a) entitled (you'll be paid to learn?), (b) underqualified (you don't have it?), (c) red flag (you'll leave once learned?). Right balance: 80% "bring", 20% "grow".

> [!question] 5. Mock interview без peer (только AI) — что lose / gain vs peer?
> Когда AI достаточен, когда не достаточен?

> [!success]- Ответ
> **AI sufficient для:** behavioral STAR drilling (AI is patient, gives structured 1-5 feedback), SQL coding (AI compiles + tests code), system design Q&A (AI knows tradeoffs from corpus).
>
> **AI insufficient для:** real-time pressure simulation (AI no body language to read), interruption handling ("interviewer cuts you off mid-answer"), HM round (AI no genuine "would I hire" intuition).
>
> **Best pattern:** AI rounds 1-3 weekly drill + 1 peer/Pramp mock per 2 недели для real-time pressure. Если только AI — final score skewed +0.5 vs real performance. Plan accordingly.

> [!question] 6. После mock day, identified top-3 weakness. Какой плохо choosed remediation period?
> 3 дня, 2 недели, 6 недель?

> [!success]- Ответ
> **2 недели** — Goldilocks zone. 3 дня = ничего muscle memory не build, ты решаешь 2-3 problems и думаешь "ok I got it" (illusion of fluency). 6 недель = motivation decays, plus loop velocity слишком медленная (real interview won't wait). 2 недели: Day 1-7 deliberate practice (rewrite stories, solve 5 problems на topic), Day 8-14 retesting via mock #2. Compare scores: D0 vs D14 — measurable improvement = ready, no improvement = re-evaluate strategy (might be confidence not skill).
