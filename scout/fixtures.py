"""Offline fixture snapshot for the demo and tests.

The token below is FICTIONAL and every number is illustrative. Fixture mode
exists so the demo and tests run without an API key; it must never be
presented as live market data. The memo labels fixture output prominently.
"""
from __future__ import annotations

from .models import Comparable, TokenSnapshot

_FIXTURE = "fixture:scout/fixtures.py (illustrative, not live data)"


def fixture_snapshot() -> TokenSnapshot:
    snap = TokenSnapshot(
        name="Scout Example Token",
        symbol="SCOUT",
        network="solana",
        token_address=None,
        coin_id=None,
        mode="fixture",
        fetched_at=None,
        price_usd=0.0421,
        market_cap_usd=4_210_000.0,
        fdv_usd=8_420_000.0,
        volume_24h_usd=318_000.0,
        liquidity_usd=512_000.0,
        holders=3_842,
        top10_holder_pct=38.5,
        age_days=74.0,
        change_24h_pct=6.2,
        change_7d_pct=-11.4,
        change_30d_pct=23.9,
        security_flags=["mint_authority_active"],
        comparables=[
            Comparable("PEER-A", 6_900_000.0, 402_000.0, _FIXTURE),
            Comparable("PEER-B", 2_300_000.0, 121_000.0, _FIXTURE),
            Comparable("PEER-C", 11_500_000.0, 890_000.0, _FIXTURE),
        ],
    )
    for name in (
        "price_usd", "market_cap_usd", "fdv_usd", "volume_24h_usd",
        "liquidity_usd", "holders", "top10_holder_pct", "age_days",
        "change_24h_pct", "change_7d_pct", "change_30d_pct",
        "security_flags",
    ):
        snap.sources[name] = _FIXTURE
    return snap
