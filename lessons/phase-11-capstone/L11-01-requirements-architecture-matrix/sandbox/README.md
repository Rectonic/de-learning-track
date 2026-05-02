# Sandbox — L11-01

## Goal

Заполнить три документа, которые становятся фундаментом capstone defense.

## Files to produce

1. `requirements.md` — F + NFR + C, всё пронумеровано.
2. `architecture-matrix.md` — таблица решений, ≥20 строк, 5 помечены ✓ для ADR.
3. `c4-context.excalidraw.md` — Level 1 диаграмма.
4. `c4-containers.excalidraw.md` — Level 2 (создать самостоятельно).

## Walkthrough

### 1. Open `requirements.md`
Пройдись и для каждой строки спроси: "это про **что делать** (F), про **как именно** (NFR), или про **что не сдвинуть** (C)?". Если строка двусмысленна — переформулируй.

### 2. Open `architecture-matrix.md`
Для каждой строки убедись:
- В колонке Req есть конкретная ссылка (F1, NFR3, C2).
- В колонке Options ≥2 альтернативы (если только одна — это не выбор).
- Trade-off конкретный, не "удобнее" / "проще".
- Если решение нагружённое — пометить ADR ✓.

### 3. Excalidraw L1 + L2
- L1: 5 sources → 1 box → 4 consumers + 3 people. Не больше.
- L2: внутри 1 box раскрыть 8-12 containers с типом (S3=storage, dbt=transform, Astronomer=orchestration).

### 4. Mock defense (15 мин)
Запиши себя audio: "Я строю Retail 360. Покажу C4 L1 [...]. Ключевые решения: 5 ADR. Trade-offs: ..." — слушай в воспроизведении, ловишь места где не знаешь что сказать.

## Acceptance

- [ ] `requirements.md` содержит ≥9 F, ≥7 NFR с измеримыми targets, ≥7 C с reasons.
- [ ] `architecture-matrix.md` содержит ≥20 строк, ≥3 секции (ingest/storage/compute/...).
- [ ] 5 решений помечены ✓ для будущих ADRs.
- [ ] C4 L1 нарисован, 5 sources + 4 consumers + central box.
- [ ] C4 L2 содержит 8-12 containers внутри Retail 360 box.
- [ ] Каждое решение в матрице trace-able до requirement (нет orphan choices).
