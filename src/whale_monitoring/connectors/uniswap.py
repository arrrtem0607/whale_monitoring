from __future__ import annotations

from typing import List, Dict

import httpx
import logging


logger = logging.getLogger(__name__)



class UniswapV3SubgraphClient:
    """Client for querying Uniswap v3 subgraph."""

    def __init__(self, subgraph_url: str) -> None:
        self.client = httpx.Client(
            base_url=subgraph_url, timeout=20.0, follow_redirects=False
        )

    def fetch_swaps(self, pool_ids: List[str], since: int, min_usd: float) -> List[Dict[str, object]]:
        probe_query = """
        query {
          swaps(first: 1, orderBy: timestamp, orderDirection: desc) { id }
        }
        """
        try:
            probe_resp = self.client.post("", json={"query": probe_query})
            probe_resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code in {301, 302, 307, 308}:
                raise RuntimeError(
                    "Hosted service EOL. Use Gateway + API Key + Subgraph ID"
                ) from exc
            raise
        except httpx.RequestError as exc:
            raise RuntimeError(f"Uniswap subgraph request error: {exc}") from exc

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
        try:
            resp = self.client.post("", json={"query": query, "variables": variables})
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code in {301, 302, 307, 308}:
                raise RuntimeError(
                    "Hosted service EOL. Use Gateway + API Key + Subgraph ID"
                ) from exc
            raise RuntimeError(
                f"Uniswap subgraph HTTP {exc.response.status_code}"
            ) from exc
        except httpx.RequestError as exc:
            raise RuntimeError(f"Uniswap subgraph request error: {exc}") from exc
        data = resp.json()
        swaps = data.get("data", {}).get("swaps", [])
        logger.debug("Uniswap swaps fetched: %d", len(swaps))
        return swaps
