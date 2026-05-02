# Sandbox — L00-07

В этом sandbox нет docker — только промпты и шаблон лога.

## Файлы

- `templates/01-socratic.md` — шаблон Socratic-промпта.
- `templates/02-senior-review.md` — шаблон senior code review.
- `templates/03-threat-model.md` — шаблон threat model.
- `templates/04-refactor.md` — шаблон refactor proposal.
- `templates/review-log.md` — шаблон лога ревью.
- `exercises/01-first-review.md` — прогон первого ревью на своём коде.
- `exercises/02-prompt-ab.md` — A/B-тест: обычный промпт vs structured.

## Использование

```bash
mkdir -p ~/projects/retail-360-data-platform/docs/ai-prompts
mkdir -p ~/projects/retail-360-data-platform/docs/reviews
cp templates/0*.md ~/projects/retail-360-data-platform/docs/ai-prompts/
cp templates/review-log.md ~/projects/retail-360-data-platform/docs/reviews/0000-template.md
```
