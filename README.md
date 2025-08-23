# Whale Monitoring

Prototype service for tracking large swaps ("whales") on Uniswap v3 pools involving WETH on Ethereum.

## Stage A: CLI

Fetches pools from DexScreener, queries recent swaps from the Uniswap v3 subgraph and prints whale trades to stdout.

### Usage

```bash
pip install -e .
cp .env.example .env  # edit if needed
python -m whale_monitoring.cli
```
