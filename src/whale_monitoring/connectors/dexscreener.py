from __future__ import annotations

from typing import List, Dict

import httpx


class DexScreenerClient:
    """Client for interacting with DexScreener API."""

    WETH_ADDRESS = "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"

    def __init__(self, base_url: str = "https://api.dexscreener.com") -> None:
        self.base_url = base_url.rstrip("/")
        self.client = httpx.Client(base_url=self.base_url, timeout=10.0)

    def get_weth_pairs(
        self,
        chain: str = "ethereum",
        dex: str = "uniswapv3",
        min_liquidity: float = 1_000_000,
        top_n: int = 20,
    ) -> List[Dict[str, object]]:
        """Return top-N pools involving WETH filtered by liquidity and DEX."""

        url = f"/latest/dex/tokens/{chain}/{self.WETH_ADDRESS}"
        resp = self.client.get(url)
        resp.raise_for_status()
        data = resp.json()

        pairs: List[Dict[str, object]] = []
        for pair in data.get("pairs", []):
            if pair.get("dexId") != dex:
                continue
            liquidity = pair.get("liquidity", {}).get("usd") or 0
            if liquidity < min_liquidity:
                continue
            pairs.append(
                {
                    "pool_id": pair["pairAddress"],
                    "token0_symbol": pair["baseToken"]["symbol"],
                    "token1_symbol": pair["quoteToken"]["symbol"],
                    "liquidity_usd": liquidity,
                    "url": pair.get("url"),
                }
            )

        pairs.sort(key=lambda p: p["liquidity_usd"], reverse=True)
        return pairs[:top_n]
