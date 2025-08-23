from __future__ import annotations

from typing import List, Dict

import logging
import httpx


logger = logging.getLogger(__name__)


class UniswapV3SubgraphClient:
    """Client for querying Uniswap v3 subgraph."""

    def __init__(self, subgraph_url: str, api_key: str) -> None:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        self.client = httpx.Client(
            base_url=subgraph_url,
            headers=headers,
            timeout=20.0,
            follow_redirects=False,
        )

    def fetch_swaps(self, pool_ids: List[str], since: int, min_usd: float) -> List[Dict[str, object]]:
        probe_query = "query{ _meta { block { number } } }"
        try:
            probe_resp = self.client.post("", json={"query": probe_query})
            probe_resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status in {301, 302, 307, 308}:
                raise RuntimeError(
                    "Hosted service EOL. Use Gateway + API Key + Subgraph ID",
                ) from exc
            if status == 401:
                raise RuntimeError("Unauthorized: check GRAPH_API_KEY") from exc
            if status == 404:
                raise RuntimeError("Subgraph not found: check UNIV3_SUBGRAPH_ID") from exc
            if status == 400:
                raise RuntimeError("Bad request: check query and variables") from exc
            raise RuntimeError(f"Uniswap subgraph HTTP {status}") from exc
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
            status = exc.response.status_code
            if status in {301, 302, 307, 308}:
                raise RuntimeError(
                    "Hosted service EOL. Use Gateway + API Key + Subgraph ID",
                ) from exc
            raise RuntimeError(f"Uniswap subgraph HTTP {status}") from exc
        except httpx.RequestError as exc:
            raise RuntimeError(f"Uniswap subgraph request error: {exc}") from exc
        data = resp.json()
        if "errors" in data:
            logger.error("Uniswap subgraph errors: %s", data["errors"])
            raise RuntimeError("Uniswap subgraph returned errors")
        swaps = data.get("data", {}).get("swaps", [])
        logger.debug("Uniswap swaps fetched: %d", len(swaps))
        return swaps

