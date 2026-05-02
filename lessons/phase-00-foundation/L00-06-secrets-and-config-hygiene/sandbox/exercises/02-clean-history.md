# Exercise 02 — почисти leak из истории

Цель: научиться удалять секрет из git history (а не просто из текущего состояния).

## Сценарий

В отдельном тестовом репо `~/scratch/leak-demo`:

```bash
mkdir -p ~/scratch/leak-demo && cd ~/scratch/leak-demo
git init
echo "AWS_KEY=AKIAIOSFODNN7EXAMPLE" > .env
git add .env && git commit -m "feat: add config"
echo "# README" > README.md
git add README.md && git commit -m "docs: add readme"
echo "FIXED" > .env
git add .env && git commit -m "fix: remove key"   # <-- НЕ помогает
```

Проверь: `git log --all -p -- .env` — старая версия с ключом видна. Это критично.

## Решение через git filter-repo

```bash
brew install git-filter-repo
git filter-repo --path .env --invert-paths --force
git log --all -p -- .env   # пусто
```

Если репо был запушен:
```bash
git push --force-with-lease origin main
```

Уведомить коллабораторов: им надо переклонить репо (старый клон содержит leak).

## Размышление

- Почему `--force-with-lease`, а не `--force`? *Защищает от перезаписи чужих коммитов: если кто-то запушил после тебя, ты получишь ошибку, а не сотрёшь его работу.*
- Что **обязательно** сделать ДО filter-repo? *Ротацию ключа. Чистка истории — это вторая мера, не первая.*
