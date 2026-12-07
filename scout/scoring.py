"""Transparent, rule-based risk score.

The score is a deterministic function of the snapshot: every factor states
its rule, the observed value, and the points it contributed. There is no
model and no hidden weighting, so a reader can recompute the score by hand
from the memo. Higher = riskier. Missing data scores as uncertainty, never
as safety.
"""
from __future__ import annotations

from dataclasses import dataclass

from .models import TokenSnapshot


@dataclass
class Factor:
    name: str
    rule: str
    observed: str
    points: float
    max_points: float


@dataclass
class RiskScore:
    total: float
    max_total: float
    band: str
    factors: list[Factor]


def _fmt_usd(v: float | None) -> str:
    return "unavailable" if v is None else f"${v:,.0f}"


def score(snap: TokenSnapshot) -> RiskScore:
    factors: list[Factor] = []

    # Liquidity depth (0-20)
    liq = snap.liquidity_usd
    if liq is None:
        pts, obs = 12.0, "unavailable (scored as uncertainty)"
    elif liq >= 1_000_000:
        pts, obs = 0.0, _fmt_usd(liq)
    elif liq >= 250_000:
        pts, obs = 6.0, _fmt_usd(liq)
    elif liq >= 50_000:
        pts, obs = 12.0, _fmt_usd(liq)
    else:
        pts, obs = 20.0, _fmt_usd(liq)
    factors.append(Factor(
        "Liquidity depth",
        ">= $1M: 0, >= $250k: 6, >= $50k: 12, below: 20, missing: 12",
        obs, pts, 20))

    # Holder concentration (0-20)
    top10 = snap.top10_holder_pct
    if top10 is None:
        pts, obs = 12.0, "unavailable (scored as uncertainty)"
    elif top10 < 20:
        pts, obs = 0.0, f"{top10:.1f}%"
    elif top10 < 40:
        pts, obs = 8.0, f"{top10:.1f}%"
    elif top10 < 60:
        pts, obs = 14.0, f"{top10:.1f}%"
    else:
        pts, obs = 20.0, f"{top10:.1f}%"
    factors.append(Factor(
        "Top-10 holder concentration",
        "< 20%: 0, < 40%: 8, < 60%: 14, >= 60%: 20, missing: 12",
        obs, pts, 20))

    # Volume relative to market cap (0-15)
    if snap.volume_24h_usd is None or not snap.market_cap_usd:
        pts, obs = 8.0, "unavailable (scored as uncertainty)"
    else:
        ratio = snap.volume_24h_usd / snap.market_cap_usd
        obs = f"{ratio:.2f}x market cap in 24h"
        if ratio >= 0.10:
            pts = 0.0
        elif ratio >= 0.03:
            pts = 5.0
        elif ratio >= 0.01:
            pts = 10.0
        else:
            pts = 15.0
    factors.append(Factor(
        "24h volume / market cap",
        ">= 0.10x: 0, >= 0.03x: 5, >= 0.01x: 10, below: 15, missing: 8",
        obs, pts, 15))

    # FDV overhang (0-15)
    if snap.fdv_usd is None or not snap.market_cap_usd:
        pts, obs = 8.0, "unavailable (scored as uncertainty)"
    else:
        mult = snap.fdv_usd / snap.market_cap_usd
        obs = f"FDV is {mult:.2f}x market cap"
        if mult <= 1.5:
            pts = 0.0
        elif mult <= 3:
            pts = 5.0
        elif mult <= 6:
            pts = 10.0
        else:
            pts = 15.0
    factors.append(Factor(
        "FDV overhang",
        "<= 1.5x: 0, <= 3x: 5, <= 6x: 10, above: 15, missing: 8",
        obs, pts, 15))

    # Token age (0-10)
    age = snap.age_days
    if age is None:
        pts, obs = 6.0, "unavailable (scored as uncertainty)"
    elif age >= 180:
        pts, obs = 0.0, f"{age:.0f} days"
    elif age >= 60:
        pts, obs = 4.0, f"{age:.0f} days"
    elif age >= 14:
        pts, obs = 7.0, f"{age:.0f} days"
    else:
        pts, obs = 10.0, f"{age:.0f} days"
    factors.append(Factor(
        "Token age",
        ">= 180d: 0, >= 60d: 4, >= 14d: 7, below: 10, missing: 6",
        obs, pts, 10))

    # Security flags (0-20, 10 per flag, capped)
    n = len(snap.security_flags)
    pts = min(20.0, 10.0 * n)
    obs = ", ".join(snap.security_flags) if n else "none reported"
    factors.append(Factor(
        "Security flags",
        "10 points per reported flag, capped at 20",
        obs, pts, 20))

    total = sum(f.points for f in factors)
    max_total = sum(f.max_points for f in factors)
    if total < 25:
        band = "lower"
    elif total < 50:
        band = "moderate"
    elif total < 75:
        band = "elevated"
    else:
        band = "high"
    return RiskScore(total=total, max_total=max_total, band=band, factors=factors)
