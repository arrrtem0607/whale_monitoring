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

The CLI requires a Graph API key and the Uniswap v3 subgraph ID. Set them in your
`.env` file:

```
GRAPH_GATEWAY=https://gateway.thegraph.com/api
GRAPH_API_KEY=your_key
UNIV3_SUBGRAPH_ID=subgraph_id
```

You can obtain an API key in [Subgraph Studio](https://thegraph.com/studio) and
find the Uniswap v3 subgraph ID in the [Graph Explorer](https://thegraph.com/explorer/).
