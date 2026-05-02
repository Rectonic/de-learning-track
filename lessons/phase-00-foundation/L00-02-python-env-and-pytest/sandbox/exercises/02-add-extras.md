# Exercise 02 — добавь optional-dependencies

1. В `pyproject.toml` добавь группу:
   ```toml
   [project.optional-dependencies]
   aws = ["boto3>=1.34"]
   docs = ["mkdocs-material>=9.5"]
   ```
2. `uv sync --extra aws` — установит boto3.
3. `uv pip list | grep boto3` — проверка.
4. Закоммить: `chore(deps): add aws and docs optional groups`.

## Размышление

- Почему `aws` не в основных deps? *Не каждый, кто использует пакет, работает с AWS. Optional-deps снижают вес production-образа и время install.*
