# Scenario 03 — git bisect

Цель: за 5 шагов найти коммит, который сломал тест, на истории из 16 коммитов.

## Подготовка

```bash
cd retail-360-data-platform
git checkout main

# создаём 16 dummy коммитов; в коммите #11 «ломаем» test
for i in $(seq 1 16); do
  echo "iteration $i" >> docs/changelog.md
  if [ "$i" = "11" ]; then echo "BROKEN" >> docs/changelog.md; fi
  git add docs/changelog.md
  git commit -m "chore(changelog): iteration $i"
done

# тест: проверяем, что в файле НЕТ строки BROKEN
cat > /tmp/check.sh <<'EOF'
#!/bin/bash
if grep -q "BROKEN" docs/changelog.md; then
  exit 1
fi
exit 0
EOF
chmod +x /tmp/check.sh
```

## Bisect

```bash
git bisect start
git bisect bad HEAD
git bisect good HEAD~16
git bisect run /tmp/check.sh
```

`bisect run` автоматически проверяет середину, делит интервал. На 4–5 шаге найдёт коммит, где впервые появился `BROKEN`.

## Завершение

```bash
git bisect reset
```

## Размышление

- Что было бы, если коммиты были не атомарны (например, 16 коммитов в виде «update update update»)?
  *Bisect нашёл бы коммит, но не подсказал бы, какая именно правка внутри коммита виновата.*

- Запиши в [[80_Gap Log]] разницу во времени между тремя сценариями: ручной поиск (10 минут), git bisect manual (5 минут), git bisect run (1 минута).
