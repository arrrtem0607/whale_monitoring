from __future__ import annotations

from typing import List, Dict

import httpx
import logging


logger = logging.getLogger(__name__)



class UniswapV3SubgraphClient:
    """Client for querying Uniswap v3 subgraph."""

    def __init__(self, subgraph_url: str, graph_api_key: str) -> None:
        headers = {
            "Authorization": f"Bearer {graph_api_key}",
            "Content-Type": "application/json",
        }
        self.client = httpx.Client(
            base_url=subgraph_url,
            headers=headers,
            timeout=30.0,
            follow_redirects=False,
        )

    def fetch_swaps(
        self, pool_ids: List[str], since: int, min_usd: float
    ) -> List[Dict[str, object]]:
        probe = {"query": "query{ _meta { block { number } } }"}
        try:
            probe_resp = self.client.post("", json=probe, timeout=30)
            probe_resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status == 401:
                logger.error(
                    "Subgraph auth failed (401). Check GRAPH_API_KEY"
                )
            elif status == 404:
                logger.error(
                    "Subgraph not found (404). Check UNIV3_SUBGRAPH_ID"
                )
            elif status == 400:
                logger.error(
                    "Bad request to subgraph (400). Check request body/env vars"
                )
            if status in {301, 302, 307, 308}:
                raise RuntimeError(
                    "Hosted service EOL. Use Gateway + API Key + Subgraph ID"
                ) from exc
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
            resp = self.client.post(
                "", json={"query": query, "variables": variables}
            )
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status in {301, 302, 307, 308}:
                raise RuntimeError(
                    "Hosted service EOL. Use Gateway + API Key + Subgraph ID"
                ) from exc
            raise RuntimeError(f"Uniswap subgraph HTTP {status}") from exc
        except httpx.RequestError as exc:
            raise RuntimeError(f"Uniswap subgraph request error: {exc}") from exc
        data = resp.json()
        if data.get("errors"):
            logger.error("Uniswap subgraph errors: %s", data["errors"])
        swaps = data.get("data", {}).get("swaps", [])
        logger.debug("Uniswap swaps fetched: %d", len(swaps))
        return swaps
