# Sandbox — L11-02

## Goal

Заполнить 5 ADR'ов, выйденных из L11-01 матрицы. Каждый ADR — самостоятельный документ, который сможет прочитать новый join команды через 1 год без context.

## Files

- `adr-0010-storage-format.md` — Iceberg (готовый эталон).
- `adr-0011-query-engine.md` — Athena (готовый эталон).
- `adr-0012-batch-compute.md` — EMR Serverless (готовый эталон).
- `adr-0013-stream-engine.md` — Spark Streaming (готовый эталон).
- `adr-0014-orchestration.md` — Astronomer + MWAA (готовый эталон).

## Workflow

### Step 1 — Read эталоны
Открой все 5 — обрати внимание на:
- В каждом есть **минимум 3 alternatives с конкретными rejection reasons**.
- Trigger to revisit — **numeric**, не "когда плохо".
- Verification — **metric + target + source + frequency**.

### Step 2 — Adapt for your project
Если твой capstone = НЕ Retail 360, перепиши Context с твоими requirements (F/NFR/C).

### Step 3 — Cross-reference review
- Open `decisions/README.md` (создать), индексируй все ADRs.
- Каждый ADR должен ссылаться на 1+ requirement из L11-01.
- Каждый ADR должен ссылаться на ADRs которые его enabled (e.g., ADR-0011 → ADR-0010).

### Step 4 — Mock defense
Для каждого ADR засекай 60 секунд, defend голосом по структуре:
1. Context (15s)
2. Decision (10s)
3. Why not alternatives (15s)
4. Trade-off accept (10s)
5. Trigger (10s)

Если не укладываешься — ADR слишком объёмный или ты не знаешь содержание.

### Step 5 — Critic round
Используй AI prompt из README "ADR critic" — атакуй каждый ADR, найди слабые места.

## Acceptance

- [ ] 5 ADRs полностью заполнены по template.
- [ ] Каждый ADR имеет ≥3 rejected alternatives с reasons.
- [ ] Каждый ADR имеет numeric trigger to revisit.
- [ ] Каждый ADR имеет ≥4 verification metrics с target + frequency.
- [ ] Cross-references между ADRs (e.g., 0011 → 0010, 0013 → 0010 + 0012).
- [ ] `decisions/README.md` индексирует все 5 ADRs.
- [ ] Mock defense каждого ADR за 60s выполним без подсматривания.
