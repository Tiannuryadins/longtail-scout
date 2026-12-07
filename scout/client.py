"""CoinGecko API client (live mode).

The API key is read from the COINGECKO_API_KEY environment variable (loaded
from a local .env file by the CLI) and sent as the ``x-cg-pro-api-key``
header. It is never printed, logged, or written to disk by this code.

Endpoints used (CoinGecko API v3, Analyst plan):
- GET /coins/{id}                                    market data, changes
- GET /onchain/networks/solana/tokens/{address}      Solana token + pools
- GET /onchain/networks/solana/tokens/{address}/pools  DEX pool liquidity
- GET /search?query=...                              resolve a ticker

Parsing is defensive: any field the API does not return stays ``None`` and
the memo reports it as unavailable. Nothing is estimated or fabricated.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Callable

from .models import TokenSnapshot
from .solana import is_valid_solana_address

DEFAULT_BASE_URL = "https://pro-api.coingecko.com/api/v3"

# transport(url, headers) -> parsed JSON dict. Injectable for tests.
Transport = Callable[[str, dict], dict]


class CoinGeckoError(RuntimeError):
    pass


def _default_transport(url: str, headers: dict) -> dict:
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        # Never include the key or headers in the error.
        raise CoinGeckoError(f"CoinGecko API returned HTTP {e.code} for {url.split('?')[0]}") from None
    except urllib.error.URLError as e:
        raise CoinGeckoError(f"Could not reach CoinGecko API: {e.reason}") from None


def _num(value) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


class CoinGeckoClient:
    def __init__(self, api_key: str | None = None,
                 base_url: str | None = None,
                 transport: Transport | None = None):
        self.api_key = api_key if api_key is not None else os.environ.get("COINGECKO_API_KEY", "")
        self.base_url = (base_url or os.environ.get("COINGECKO_BASE_URL")
                         or DEFAULT_BASE_URL).rstrip("/")
        self.transport = transport or _default_transport

    def _get(self, path: str, params: dict | None = None) -> dict:
        if not self.api_key:
            raise CoinGeckoError(
                "COINGECKO_API_KEY is not set. Copy .env.example to .env and "
                "add your key, or run the fixture demo with --fixture.")
        url = f"{self.base_url}{path}"
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {"accept": "application/json", "x-cg-pro-api-key": self.api_key}
        return self.transport(url, headers)

    # -- snapshot builders -------------------------------------------------

    def snapshot_by_coin_id(self, coin_id: str) -> TokenSnapshot:
        data = self._get(f"/coins/{urllib.parse.quote(coin_id)}", {
            "localization": "false", "tickers": "false",
            "market_data": "true", "community_data": "false",
            "developer_data": "false",
        })
        return self._from_coin_payload(coin_id, data)

    def snapshot_by_solana_address(self, address: str) -> TokenSnapshot:
        if not is_valid_solana_address(address):
            raise CoinGeckoError(f"Not a valid Solana address: {address}")
        token = self._get(f"/onchain/networks/solana/tokens/{address}")
        pools = self._get(f"/onchain/networks/solana/tokens/{address}/pools")
        return self._from_onchain_payload(address, token, pools)

    def search(self, query: str) -> list[dict]:
        data = self._get("/search", {"query": query})
        return data.get("coins", []) if isinstance(data, dict) else []

    # -- parsing (pure, unit-tested with recorded-shape payloads) ----------

    def _from_coin_payload(self, coin_id: str, data: dict) -> TokenSnapshot:
        md = data.get("market_data", {}) or {}
        src = f"coingecko:GET /coins/{coin_id} market_data"
        snap = TokenSnapshot(
            name=data.get("name") or coin_id,
            symbol=(data.get("symbol") or "").upper() or coin_id.upper(),
            coin_id=coin_id,
            mode="live",
            fetched_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
            price_usd=_num((md.get("current_price") or {}).get("usd")),
            market_cap_usd=_num((md.get("market_cap") or {}).get("usd")),
            fdv_usd=_num((md.get("fully_diluted_valuation") or {}).get("usd")),
            volume_24h_usd=_num((md.get("total_volume") or {}).get("usd")),
            change_24h_pct=_num(md.get("price_change_percentage_24h")),
            change_7d_pct=_num(md.get("price_change_percentage_7d")),
            change_30d_pct=_num(md.get("price_change_percentage_30d")),
        )
        # Solana contract address, when CoinGecko lists one.
        platforms = data.get("platforms") or {}
        addr = platforms.get("solana")
        if addr and is_valid_solana_address(addr):
            snap.token_address = addr
        for name in ("price_usd", "market_cap_usd", "fdv_usd", "volume_24h_usd",
                     "change_24h_pct", "change_7d_pct", "change_30d_pct"):
            snap.sources[name] = src
        return snap

    def _from_onchain_payload(self, address: str, token: dict,
                              pools: dict) -> TokenSnapshot:
        attrs = ((token.get("data") or {}).get("attributes") or {})
        src_token = f"coingecko:GET /onchain/networks/solana/tokens/{address}"
        src_pools = f"coingecko:GET /onchain/networks/solana/tokens/{address}/pools"
        snap = TokenSnapshot(
            name=attrs.get("name") or "Unknown token",
            symbol=(attrs.get("symbol") or "???").upper(),
            token_address=address,
            mode="live",
            fetched_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
            price_usd=_num(attrs.get("price_usd")),
            market_cap_usd=_num(attrs.get("market_cap_usd")),
            fdv_usd=_num(attrs.get("fdv_usd")),
            volume_24h_usd=_num((attrs.get("volume_usd") or {}).get("h24")),
        )
        for name in ("price_usd", "market_cap_usd", "fdv_usd", "volume_24h_usd"):
            snap.sources[name] = src_token

        # Sum reserve liquidity across the token's Solana DEX pools.
        pool_rows = pools.get("data") or []
        reserves = []
        for row in pool_rows:
            val = _num(((row or {}).get("attributes") or {}).get("reserve_in_usd"))
            if val is not None:
                reserves.append(val)
        if reserves:
            snap.liquidity_usd = sum(reserves)
            snap.sources["liquidity_usd"] = (
                f"{src_pools} attributes.reserve_in_usd summed over "
                f"{len(reserves)} pool(s)")
        return snap
