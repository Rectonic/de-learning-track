# Exercise 01 — почини плохой README

В файле `bad-readme.md` (создай руками — копируй текст ниже) лежит реалистично-плохой README. Перепиши его в `good-readme.md` по 7-секционному шаблону.

## bad-readme.md (стартовый материал)

```
# data-pipeline

This project was started in 2024 by Vasily and now is maintained by 4 people.
Originally we used MySQL but switched to Postgres in v0.3 because of better JSON support.

## How to install on Ubuntu

sudo apt-get update
sudo apt-get install -y python3.11 python3.11-venv postgresql-client docker.io
... (40 строк команд)

## TODO

- [ ] add Spark job
- [ ] migrate to AWS
- [ ] write more tests

## Contributors

@user1, @user2, @user3, ...
```

## Что делать

1. Реши, **что вообще делает проект** (если по README не понятно — придумай реалистично).
2. Напиши tagline.
3. Перенеси install-инструкции в Quick Start (≤5 команд через make).
4. Историю → CHANGELOG.md (создай заглушку).
5. TODO → Issues (заглушка-комментарий).
6. Contributors удали — GitHub сам показывает.
7. Сравни длину: было / стало.

## Размышление

- Что было самой большой проблемой исходного README? *Не отвечает на «что это» в первые 30 секунд. Всё остальное — вторично.*
