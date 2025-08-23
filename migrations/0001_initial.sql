CREATE TABLE pools (
  pool_id TEXT PRIMARY KEY,
  dex TEXT,
  token0_symbol TEXT,
  token1_symbol TEXT,
  token0_address TEXT,
  token1_address TEXT,
  fee_tier INTEGER,
  liquidity_usd NUMERIC,
  last_seen_at TIMESTAMP
);

CREATE TABLE swaps (
  swap_id TEXT PRIMARY KEY,
  tx_hash TEXT,
  pool_id TEXT REFERENCES pools(pool_id),
  timestamp INTEGER,
  amount_usd NUMERIC,
  amount0 NUMERIC,
  amount1 NUMERIC,
  sender TEXT,
  recipient TEXT,
  is_whale BOOLEAN,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_swaps_tx_hash ON swaps(tx_hash);
CREATE INDEX idx_swaps_is_whale ON swaps(is_whale);

CREATE TABLE alerts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  swap_id TEXT REFERENCES swaps(swap_id),
  channel TEXT,
  status TEXT,
  sent_at TIMESTAMP,
  error TEXT
);

CREATE TABLE settings (
  key TEXT PRIMARY KEY,
  value TEXT
);
