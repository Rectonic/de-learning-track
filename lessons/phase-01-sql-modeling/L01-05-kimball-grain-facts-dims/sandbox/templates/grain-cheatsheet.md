# Grain cheatsheet

## Форма декларации
> «One row per [сущность] per [время] per [группировка]».

## Примеры
- **fct_orders:** one row per order line per day.
- **fct_page_views:** one row per page view per session.
- **fct_subscription_events:** one row per subscription state change per timestamp.
- **fct_inventory_snapshot:** one row per SKU per warehouse per day (snapshot).

## Признаки правильно объявленного grain
- Можно проверить тестом: `count(*) == count(DISTINCT business_key + dt)`.
- Любой агрегат метрики тривиален: `sum(amount)`, `count(distinct customer_sk)`.
- Двойного счёта при JOIN с dim'ами не возникает (если dim правильно SCD2 или type 1).

## Признаки сломанного grain
- Сумма метрики разная при разных GROUP BY.
- Нужны DISTINCT для базовых счётчиков.
- Логика «исключения дубликатов» висит в каждом запросе.
