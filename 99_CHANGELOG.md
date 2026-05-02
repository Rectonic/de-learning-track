# Vault Changelog

> Что менялось в vault `lessons/` слоe. Каждая запись — одна milestone из `~/.claude/plans/ancient-plotting-frog.md`. Детали реализации — git history в проектном репо.

## 2026-04-29 — M4 complete (final milestone)

**Built 28 lessons across Phase 08-11** + final navigation/validation infrastructure.

### Phase 08 — Kafka & streaming (8 lessons)
- L08-01 KRaft local · L08-02 producer keys/partitions · L08-03 consumer groups · L08-04 schema registry/Avro
- L08-05 Spark Structured Streaming · L08-06 watermark/late events · L08-07 dedup + DLQ · L08-08 replay/offsets

### Phase 09 — AWS, IaC, security, cost (8 lessons)
- L09-01 Free Tier setup · L09-02 LocalStack · L09-03 Terraform S3 · L09-04 Glue+Athena
- L09-05 IAM least privilege · L09-06 Secrets Manager+OIDC · L09-07 S3 lifecycle · L09-08 MWAA vs EMR Serverless ADR

### Phase 10 — Quality, observability, governance (6 lessons)
- L10-01 quality dimensions · L10-02 dbt-expectations advanced · L10-03 Great Expectations
- L10-04 OpenLineage+Marquez · L10-05 freshness/volume/alerts · L10-06 incident sim+postmortem

### Phase 11 — Capstone & system design (6 lessons)
- L11-01 requirements→architecture matrix · L11-02 ADR practice (5 ADRs) · L11-03 cost defense
- L11-04 security/governance review · L11-05 demo+design defense · L11-06 mock interview round

### Infrastructure
- `00_LESSON_INDEX.md` — все 99 уроков перечислены, Dataview-ready.
- `01_COURSE_MAP.md` — Phase 08-11 cross-refs добавлены.
- `anki/master.tsv` — 640 cards from 99 lessons (rebuilt).
- `scripts/validate_lessons.py` — 0 problems on 99 lessons.

**Course is feature-complete.** All 99 atomic lessons created across 11 phases (~182 учебных часов).

## 2026-04-26 — M3 complete

Built Phase 05 (10), Phase 06 (8), Phase 07 (10) = 28 lessons.

## 2026-04-22 — M2 complete

Built Phase 02 (10), Phase 03 (8), Phase 04 (8) = 26 lessons.

## 2026-04-18 — M1 complete

Built Phase 00 (7) + Phase 01 (10) = 17 lessons. Foundation pack ready for user.
Created: `lessons/_shared/`, `lessons/00_LESSON_INDEX.md`, `anki/build_anki_master.py`,
`scripts/validate_lessons.py`, `external-repos/CATALOG.md`, base templates.

---

## Conventions

- Lessons follow `L<phase>-<order>-<kebab-slug>` naming.
- Each lesson has 14 README sections per template + quiz + anki + external-repos + sandbox.
- Anki GUID format: `lXXYY<aNN>` — guarantees uniqueness across all decks.
- Validator must return **0 problems** before any milestone is marked complete.
