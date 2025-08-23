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

The CLI requires a Graph Gateway API key and the Uniswap v3 subgraph ID. Set them
in your `.env` file:

```
GRAPH_GATEWAY=https://gateway.thegraph.com/api
GRAPH_API_KEY=<YOUR_LONG_GATEWAY_KEY>
UNIV3_SUBGRAPH_ID=<UNISWAP_V3_ETHEREUM_SUBGRAPH_ID>
```

The API key is sent via the `Authorization: Bearer` header and must **not** be
embedded in the URL.

You can obtain an API key in [Subgraph Studio](https://thegraph.com/studio) and
find the Uniswap v3 subgraph ID in the [Graph Explorer](https://thegraph.com/explorer/).
