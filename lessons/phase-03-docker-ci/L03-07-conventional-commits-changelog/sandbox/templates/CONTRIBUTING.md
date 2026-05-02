# Contributing

## Commit messages

Используем [Conventional Commits](https://www.conventionalcommits.org/).

```
<type>(<scope>): <imperative description>

[optional body]

[optional footer with BREAKING CHANGE: ...]
```

### Types

| Type       | Semver bump | Когда                                                |
|------------|-------------|------------------------------------------------------|
| `feat`     | minor       | новая функциональность                               |
| `fix`      | patch       | bug fix                                              |
| `docs`     | none        | только документация                                  |
| `chore`    | none        | build, deps, ci                                      |
| `refactor` | none        | код без изменения поведения                          |
| `test`     | none        | добавление/правка тестов                             |
| `perf`     | patch       | performance                                          |

### Примеры

```
feat(api): add /orders endpoint with pagination
fix(parser): handle empty input array correctly
docs(readme): clarify local setup steps
chore(deps): bump pyarrow to 17.0.0
feat(auth)!: drop legacy basic auth

BREAKING CHANGE: basic auth removed, use OAuth tokens.
```

## PR workflow

1. Branch from `main`, name as `<type>/<short-slug>` (e.g., `feat/incremental-orders`).
2. Commit messages — Conventional Commits.
3. PR title — same format.
4. CI должен быть зелёным.
5. После merge — release-please откроет release PR автоматически.
