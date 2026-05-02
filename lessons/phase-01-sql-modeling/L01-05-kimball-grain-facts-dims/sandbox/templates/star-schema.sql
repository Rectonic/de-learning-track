-- Star schema для Retail 360. SCD type 2 для customer и store.
-- Grain fct_orders: one row per order line per day.

CREATE TABLE IF NOT EXISTS dim_date (
    date_sk        INT PRIMARY KEY,                      -- 20260427
    date_actual    DATE NOT NULL UNIQUE,
    year           INT,
    quarter        INT,
    month          INT,
    iso_week       INT,
    day_of_week    INT,                                  -- 0..6
    is_weekend     BOOLEAN
);

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_sk    BIGSERIAL PRIMARY KEY,                -- surrogate
    customer_id    BIGINT NOT NULL,                      -- natural
    email          TEXT,
    first_name     TEXT,
    last_name      TEXT,
    country        TEXT,
    valid_from     TIMESTAMPTZ NOT NULL,
    valid_to       TIMESTAMPTZ NULL,                     -- NULL = current
    is_current     BOOLEAN NOT NULL,
    UNIQUE (customer_id, valid_from)
);

CREATE TABLE IF NOT EXISTS dim_store (
    store_sk       BIGSERIAL PRIMARY KEY,
    store_id       BIGINT NOT NULL,
    code           TEXT,
    region         TEXT,
    country        TEXT,
    valid_from     TIMESTAMPTZ NOT NULL,
    valid_to       TIMESTAMPTZ NULL,
    is_current     BOOLEAN NOT NULL,
    UNIQUE (store_id, valid_from)
);

CREATE TABLE IF NOT EXISTS dim_product (
    product_sk     BIGSERIAL PRIMARY KEY,
    product_id     BIGINT NOT NULL UNIQUE,
    sku            TEXT,
    name           TEXT,
    category       TEXT,
    price_cents    INT
);

CREATE TABLE IF NOT EXISTS fct_orders (
    order_id          BIGINT NOT NULL,
    order_line_no     SMALLINT NOT NULL,
    date_sk           INT  NOT NULL REFERENCES dim_date(date_sk),
    customer_sk       BIGINT NOT NULL REFERENCES dim_customer(customer_sk),
    store_sk          BIGINT NOT NULL REFERENCES dim_store(store_sk),
    product_sk        BIGINT NOT NULL REFERENCES dim_product(product_sk),
    qty               INT NOT NULL,
    unit_price_cents  INT NOT NULL,
    amount_cents      BIGINT NOT NULL,                   -- qty * unit_price_cents
    status            TEXT NOT NULL,
    PRIMARY KEY (order_id, order_line_no)
);

CREATE INDEX IF NOT EXISTS idx_fct_orders_date_sk ON fct_orders(date_sk);
CREATE INDEX IF NOT EXISTS idx_fct_orders_customer_sk ON fct_orders(customer_sk);
