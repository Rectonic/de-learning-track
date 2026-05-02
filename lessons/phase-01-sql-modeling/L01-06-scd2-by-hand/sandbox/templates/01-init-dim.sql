-- Initial load dim_customer как SCD2.
-- Все клиенты source.customers становятся текущими версиями.

INSERT INTO dim_customer (customer_id, email, first_name, last_name, country, valid_from, valid_to, is_current)
SELECT customer_id, email, first_name, last_name, country, signup_ts, NULL, TRUE
FROM customers
ON CONFLICT (customer_id, valid_from) DO NOTHING;
