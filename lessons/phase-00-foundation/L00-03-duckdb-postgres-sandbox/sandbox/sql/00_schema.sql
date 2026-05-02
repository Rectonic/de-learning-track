-- Retail 360 — base OLTP schema for L00-03 sandbox
-- Mirror of what the source-system DB would look like in real life.

CREATE TABLE IF NOT EXISTS customers (
    customer_id   BIGINT PRIMARY KEY,
    email         TEXT NOT NULL UNIQUE,
    first_name    TEXT,
    last_name     TEXT,
    country       TEXT NOT NULL,
    signup_ts     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS products (
    product_id    BIGINT PRIMARY KEY,
    sku           TEXT NOT NULL UNIQUE,
    name          TEXT NOT NULL,
    category      TEXT NOT NULL,
    price_cents   INTEGER NOT NULL CHECK (price_cents >= 0)
);

CREATE TABLE IF NOT EXISTS stores (
    store_id      BIGINT PRIMARY KEY,
    code          TEXT NOT NULL UNIQUE,
    region        TEXT NOT NULL,
    country       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    order_id      BIGINT PRIMARY KEY,
    customer_id   BIGINT NOT NULL REFERENCES customers(customer_id),
    store_id      BIGINT NOT NULL REFERENCES stores(store_id),
    order_ts      TIMESTAMPTZ NOT NULL,
    amount_cents  BIGINT NOT NULL CHECK (amount_cents >= 0),
    status        TEXT NOT NULL CHECK (status IN ('placed','shipped','delivered','returned','cancelled'))
);

CREATE TABLE IF NOT EXISTS order_items (
    order_id      BIGINT NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    line_no       SMALLINT NOT NULL,
    product_id    BIGINT NOT NULL REFERENCES products(product_id),
    qty           INTEGER NOT NULL CHECK (qty > 0),
    unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents >= 0),
    PRIMARY KEY (order_id, line_no)
);
