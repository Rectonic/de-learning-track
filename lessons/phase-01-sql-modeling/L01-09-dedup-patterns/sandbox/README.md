# Sandbox — L01-09 Dedup

База: `phase-00-foundation/L00-03/sandbox`.

## Файлы
- `templates/01-types-of-dups.sql` — fixture с 4 типами дублей и SQL для их обнаружения.
- `templates/02-row-number-pattern.sql` — канонический dedup с tiebreaker chain.
- `templates/03-not-distinct.sql` — антипаттерн.
- `exercises/01-dedup-decision-tree.md` — дерево решений.

## Запуск
```bash
make up && make seed-dups
make psql
```
`seed-dups` создаёт raw_orders с искусственно внедрёнными дублями всех 4 типов.
