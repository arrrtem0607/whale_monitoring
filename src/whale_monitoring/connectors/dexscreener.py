from __future__ import annotations

from typing import Iterable, List, Dict

import httpx
import logging


logger = logging.getLogger(__name__)


class DexScreenerClient:
    """Client for interacting with DexScreener API."""

    WETH_ADDRESS = "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"

    def __init__(self, base_url: str = "https://api.dexscreener.com") -> None:
        self.base_url = base_url.rstrip("/")
        self.client = httpx.Client(
            base_url=self.base_url,
            timeout=10.0,
            headers={"User-Agent": "whale-monitoring/0.1 (https://github.com/arrrtem0607/whale_monitoring)"},
        )

    def get_weth_pairs(
        self,
        chain: str = "ethereum",
        dex_ids: Iterable[str] = ("uniswap",),
        min_liquidity: float = 1_000_000,
        top_n: int = 20,
    ) -> List[Dict[str, object]]:
        """Return top-N pools involving WETH filtered by liquidity and DEX."""

        url = f"/token-pairs/v1/{chain}/{self.WETH_ADDRESS}"
        full_url = f"{self.base_url}{url}"
        logger.debug("DexScreener URL: %s", full_url)
        try:
            resp = self.client.get(url)
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status == 403:
                raise RuntimeError(
                    "DexScreener returned 403 Forbidden – the request was blocked. "
                    "This usually means the API endpoint has changed or the IP is rate-limited."
                ) from exc
            raise RuntimeError(f"DexScreener HTTP {status}") from exc
        except httpx.RequestError as exc:
            raise RuntimeError(f"DexScreener request error: {exc}") from exc
        data = resp.json()
        if not isinstance(data, list):
            raise ValueError("Unexpected payload type")

        dex_id_set = set(dex_ids)
        total = len(data)
        dex_filtered = [p for p in data if p.get("dexId") in dex_id_set]
        label_filtered = [p for p in dex_filtered if "labels" not in p or "v3" in p.get("labels", [])]
        liq_filtered = [
            p
            for p in label_filtered
            if (p.get("liquidity", {}).get("usd") or 0) >= min_liquidity
        ]
        logger.debug(
            "DexScreener pairs: total=%d dex=%d labels=%d liquidity=%d",
            total,
            len(dex_filtered),
            len(label_filtered),
            len(liq_filtered),
        )

        pairs: List[Dict[str, object]] = []
        for pair in liq_filtered:
            liquidity = pair.get("liquidity", {}).get("usd") or 0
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
