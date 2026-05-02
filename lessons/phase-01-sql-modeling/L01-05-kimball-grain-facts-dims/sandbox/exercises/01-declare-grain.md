# Exercise 01 — объяви grain для 5 fact-таблиц

Возьми реалистичную область (e-commerce / SaaS / стриминг). Для 5 fact-таблиц объяви grain в каноничной форме «one row per ... per ... per ...».

Примеры (твоя версия — другая):
1. fct_subscription_events — one row per subscription state change per timestamp.
2. fct_page_views — one row per page view per session per user.
3. fct_inventory_snapshot — one row per SKU per warehouse per day.
4. fct_play_sessions — one row per content play session per user.
5. fct_payments — one row per payment attempt per order.

## Чек

- [ ] Каждая декларация однозначна.
- [ ] Можно написать SQL-тест на уникальность ключа grain.
- [ ] Выявил хотя бы один случай, где **не очевидно**, что считать одной строкой.
