-- Loaded automatically by `make duck` via -init flag.
-- Boots httpfs + postgres extensions and prints a hint.

INSTALL httpfs;
LOAD httpfs;
INSTALL postgres;
LOAD postgres;

.timer on
.mode duckbox

SELECT 'DuckDB ready. Try: SELECT * FROM read_parquet(''data/orders/*.parquet'') LIMIT 5;' AS hint;
