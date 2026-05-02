# Exercise 01 — спровоцируй gitleaks

Цель: убедиться, что hook **реально** ловит секреты разных типов.

1. Создай файл `tmp/leak-test.py` с следующим содержимым:
   ```python
   AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
   AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
   GITHUB_TOKEN = "ghp_AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
   PRIVATE_KEY = """-----BEGIN RSA PRIVATE KEY-----
   MIIEowIBAAKCAQEA...EXAMPLE_DO_NOT_USE
   -----END RSA PRIVATE KEY-----"""
   ```
2. `git add tmp/leak-test.py && git commit -m "test: trigger gitleaks"`.
3. Должно отклонить с указанием на конкретные строки.
4. Удали файл, не коммить.

## Чек

- [ ] AWS pattern пойман.
- [ ] GitHub PAT pattern пойман.
- [ ] Private key pattern пойман.

## Размышление

- Что делать с false-positive? *Добавить в `.gitleaksignore` конкретный finding по hash или regex. Не отключать gitleaks полностью.*
