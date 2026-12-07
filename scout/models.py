"""Data model for a token snapshot.

Every numeric field is optional: when a source does not provide a value the
field stays ``None`` and the memo says "unavailable" instead of inventing a
number. ``sources`` maps field name -> where the value came from, so each
figure in the memo can be traced back to an endpoint and field.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Comparable:
    symbol: str
    market_cap_usd: float | None
    volume_24h_usd: float | None
    source: str


@dataclass
class TokenSnapshot:
    name: str
    symbol: str
    network: str = "solana"
    token_address: str | None = None
    coin_id: str | None = None
    # "fixture" (illustrative, offline) or "live" (CoinGecko API).
    mode: str = "fixture"
    fetched_at: str | None = None

    price_usd: float | None = None
    market_cap_usd: float | None = None
    fdv_usd: float | None = None
    volume_24h_usd: float | None = None
    liquidity_usd: float | None = None
    holders: int | None = None
    top10_holder_pct: float | None = None
    age_days: float | None = None
    change_24h_pct: float | None = None
    change_7d_pct: float | None = None
    change_30d_pct: float | None = None
    # e.g. ["mint_authority_active", "freeze_authority_active"]
    security_flags: list[str] = field(default_factory=list)
    comparables: list[Comparable] = field(default_factory=list)
    # field name -> provenance string, e.g. "coingecko:/coins/{id} market_data.current_price.usd"
    sources: dict[str, str] = field(default_factory=dict)

    def source_of(self, field_name: str) -> str:
        return self.sources.get(field_name, "source not recorded")
