-- Tiny deterministic seed: enough to query joins by hand, not for benchmarks.
-- For 1M-row benchmark use `make seed-full`.

INSERT INTO customers (customer_id, email, first_name, last_name, country) VALUES
  (1, 'ada@example.com',     'Ada',     'Lovelace',   'GB'),
  (2, 'grace@example.com',   'Grace',   'Hopper',     'US'),
  (3, 'linus@example.com',   'Linus',   'Torvalds',   'FI'),
  (4, 'margaret@example.com','Margaret','Hamilton',   'US'),
  (5, 'edsger@example.com',  'Edsger',  'Dijkstra',   'NL')
ON CONFLICT (customer_id) DO NOTHING;

INSERT INTO products (product_id, sku, name, category, price_cents) VALUES
  (10, 'BK-001', 'Designing Data-Intensive Applications', 'books',     5500),
  (11, 'BK-002', 'The Pragmatic Programmer',              'books',     3200),
  (12, 'EL-001', 'Mechanical Keyboard',                   'electronics', 12000),
  (13, 'EL-002', 'USB-C Hub',                             'electronics',  4500),
  (14, 'AP-001', 'Hoodie',                                'apparel',     6500)
ON CONFLICT (product_id) DO NOTHING;

INSERT INTO stores (store_id, code, region, country) VALUES
  (100, 'AMS-01', 'EMEA-North', 'NL'),
  (101, 'BER-01', 'EMEA-North', 'DE'),
  (102, 'NYC-01', 'AMER',       'US'),
  (103, 'LON-01', 'EMEA-North', 'GB'),
  (104, 'TOK-01', 'APAC',       'JP')
ON CONFLICT (store_id) DO NOTHING;

INSERT INTO orders (order_id, customer_id, store_id, order_ts, amount_cents, status) VALUES
  (1000, 1, 103, '2026-01-12 09:14:00+00',  8700, 'delivered'),
  (1001, 2, 102, '2026-01-13 17:42:00+00', 12000, 'shipped'),
  (1002, 3, 100, '2026-02-01 11:05:00+00',  4500, 'delivered'),
  (1003, 4, 102, '2026-02-04 22:10:00+00',  9700, 'returned'),
  (1004, 5, 100, '2026-03-08 08:30:00+00',  6500, 'delivered')
ON CONFLICT (order_id) DO NOTHING;

INSERT INTO order_items (order_id, line_no, product_id, qty, unit_price_cents) VALUES
  (1000, 1, 10, 1, 5500),
  (1000, 2, 11, 1, 3200),
  (1001, 1, 12, 1, 12000),
  (1002, 1, 13, 1, 4500),
  (1003, 1, 10, 1, 5500),
  (1003, 2, 13, 1, 4200),
  (1004, 1, 14, 1, 6500)
ON CONFLICT (order_id, line_no) DO NOTHING;
