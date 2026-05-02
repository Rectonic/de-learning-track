# Exercise 01 — Build Retail 360 orders client

## Goal
Собрать рабочий клиент для (вымышленного) endpoint `GET /orders?since=...&cursor=...` который возвращает:
```json
{
  "data": [{"order_id": "...", "customer_id": "...", "amount_cents": 4200, "ordered_at": "..."}],
  "next_cursor": "abc123"
}
```

## Steps

1. Используй `APIClient` из `templates/api_client.py` как базу.
2. Напиши функцию `fetch_orders_since(client, since_iso) -> Iterator[dict]`:
   - Использует `paginate_cursor` с `path="/orders"`, `params={"since": since_iso}`.
   - Yield-ит каждый order.
3. В `main()`:
   - Считать API key из env (`Settings.from_env()` из L02-01).
   - Создать клиент через `with APIClient(...) as client:`.
   - Получить orders за последние 24 часа.
   - Записать в JSONL через `write_atomic_jsonl` (L02-02).
4. Добавь mock test через respx: 3 страницы по 50 ордеров → 150 yielded.

## Acceptance criteria
- [ ] Generator не загружает все страницы в память (проверь через `sys.getsizeof` или counting).
- [ ] При 503 на 2-й странице — retry срабатывает, пайплайн идёт дальше.
- [ ] При 401 — мгновенный `PermanentError`, без retry.
- [ ] Logs не содержат API key.
- [ ] Test runs <2 sec.

## Stretch
- Добавь `Retry-After` honoring: если 429 → wait именно столько секунд (не exp backoff).
  - Подсказка: subclass `tenacity.wait_base` или используй `wait_chain`.
