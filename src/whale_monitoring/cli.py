from __future__ import annotations

import logging
import os
import time
from datetime import datetime, timezone

from dotenv import load_dotenv

from .connectors.dexscreener import DexScreenerClient
from .connectors.uniswap import UniswapV3SubgraphClient


def main() -> None:
    load_dotenv()

    chain_id = os.getenv("CHAIN_ID", "ethereum")
    ds_url = os.getenv("DEXSCREENER_BASE_URL", "https://api.dexscreener.com")
    graph_gateway = os.getenv("GRAPH_GATEWAY", "https://gateway.thegraph.com/api")
    graph_api_key = os.getenv("GRAPH_API_KEY")
    subgraph_id = os.getenv("UNIV3_SUBGRAPH_ID")
    if not graph_api_key or not subgraph_id:
        raise SystemExit("GRAPH_API_KEY and UNIV3_SUBGRAPH_ID must be set")
    if len(graph_api_key) < 40:
        logging.warning("GRAPH_API_KEY seems too short; check if it's a placeholder")
    if any(c in subgraph_id for c in [' ', '"', "'"]):
        logging.error("UNIV3_SUBGRAPH_ID contains invalid characters")
        raise SystemExit(1)
    if not (subgraph_id.startswith("0x") and len(subgraph_id) == 66 or subgraph_id.startswith("Qm")):
        logging.warning("UNIV3_SUBGRAPH_ID doesn't look like a hex or IPFS hash")
    subgraph_url = f"{graph_gateway}/subgraphs/id/{subgraph_id}"
    min_whale_usd = float(os.getenv("MIN_WHALE_USD", "10000"))
    pool_min_liq_usd = float(os.getenv("POOL_MIN_LIQ_USD", "1000000"))
    pool_top_n = int(os.getenv("POOL_TOP_N", "20"))

    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(message)s",
    )

    ds_client = DexScreenerClient(ds_url)
    logging.info("Fetching pools from DexScreener")
    pools = ds_client.get_weth_pairs(
        chain=chain_id, min_liquidity=pool_min_liq_usd, top_n=pool_top_n
    )
    logging.info("Pools retrieved: %d", len(pools))
    if not pools:
        logging.warning("No pools returned after filtering")

    pool_ids = [p["pool_id"] for p in pools]
    since_ts = int(time.time()) - 60 * 60

    uni_client = UniswapV3SubgraphClient(subgraph_url, graph_api_key)
    logging.info("Fetching swaps since %d", since_ts)
    swaps = uni_client.fetch_swaps(pool_ids, since_ts, min_whale_usd)
    logging.info("Swaps retrieved: %d", len(swaps))
    if not swaps:
        logging.warning("No swaps returned for given pools/time range")

    for swap in swaps:
        ts = datetime.fromtimestamp(int(swap["timestamp"]), tz=timezone.utc)
        token0 = swap["pool"]["token0"]["symbol"]
        token1 = swap["pool"]["token1"]["symbol"]
        fee_tier = int(swap["pool"]["feeTier"])
        fee_pct = fee_tier / 10000
        amount_usd = float(swap["amountUSD"])
        amount0 = float(swap["amount0"])
        amount1 = float(swap["amount1"])
        tx_hash = swap["transaction"]["id"]
        sender = swap.get("sender") or ""
        recipient = swap.get("recipient") or ""
        print(
            f"{ts:%Y-%m-%d %H:%M:%S} | {token0}/{token1} (fee {fee_pct:.2f}%) | "
            f"${amount_usd:,.2f} | Δ0={amount0:.4f} Δ1={amount1:.4f} | tx {tx_hash} | {sender}->{recipient}"
        )

    logging.info("Done")


if __name__ == "__main__":
    main()
