from __future__ import annotations

from typing import List, Dict

import httpx


class UniswapV3SubgraphClient:
    """Client for querying Uniswap v3 subgraph."""

    def __init__(self, subgraph_url: str) -> None:
        self.client = httpx.Client(base_url=subgraph_url, timeout=20.0)

    def fetch_swaps(self, pool_ids: List[str], since: int, min_usd: float) -> List[Dict[str, object]]:
        query = """
        query($poolIds: [ID!], $since: Int!, $minUsd: BigDecimal!) {
          swaps(
            first: 1000,
            orderBy: timestamp,
            orderDirection: asc,
            where: {pool_in: $poolIds, timestamp_gt: $since, amountUSD_gte: $minUsd}
          ) {
            id
            timestamp
            amountUSD
            amount0
            amount1
            sender
            recipient
            pool { id token0 { symbol } token1 { symbol } feeTier }
            transaction { id }
          }
        }
        """
        variables = {"poolIds": pool_ids, "since": since, "minUsd": str(min_usd)}
        resp = self.client.post("", json={"query": query, "variables": variables})
        resp.raise_for_status()
        data = resp.json()
        return data.get("data", {}).get("swaps", [])
