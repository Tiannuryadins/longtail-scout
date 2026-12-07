"""Render a due-diligence memo where every number carries its source."""
from __future__ import annotations

from .models import TokenSnapshot
from .scoring import RiskScore, score

ATTRIBUTION = "Data by CoinGecko (https://www.coingecko.com)."


def _usd(v: float | None) -> str:
    return "unavailable" if v is None else f"${v:,.4f}" if v < 1 else f"${v:,.0f}"


def _pct(v: float | None) -> str:
    return "unavailable" if v is None else f"{v:+.1f}%"


def _line(label: str, value: str, snap: TokenSnapshot, field_name: str) -> str:
    return f"- **{label}:** {value}  \n  _source: {snap.source_of(field_name)}_"


def render_memo(snap: TokenSnapshot, risk: RiskScore | None = None) -> str:
    risk = risk or score(snap)
    out: list[str] = []
    out.append(f"# Longtail Scout memo — {snap.name} ({snap.symbol})")
    out.append("")
    if snap.mode == "fixture":
        out.append(
            "> **FIXTURE MODE — illustrative data only.** This token is fictional "
            "and every number below is sample data for demonstrating the agent. "
            "It is NOT live market data. Run with `--live` and a CoinGecko API "
            "key for a real memo.")
        out.append("")
    else:
        out.append(f"> Live data fetched at {snap.fetched_at or 'unknown time'} (UTC).")
        out.append("")
    out.append(f"- **Network:** {snap.network}")
    if snap.token_address:
        out.append(f"- **Token address:** `{snap.token_address}`")
    if snap.coin_id:
        out.append(f"- **CoinGecko coin id:** `{snap.coin_id}`")
    out.append("")
    out.append("## Market snapshot")
    out.append(_line("Price", _usd(snap.price_usd), snap, "price_usd"))
    out.append(_line("Market cap", _usd(snap.market_cap_usd), snap, "market_cap_usd"))
    out.append(_line("Fully diluted valuation", _usd(snap.fdv_usd), snap, "fdv_usd"))
    out.append(_line("24h volume", _usd(snap.volume_24h_usd), snap, "volume_24h_usd"))
    out.append(_line("Pool liquidity (Solana DEX)", _usd(snap.liquidity_usd),
                     snap, "liquidity_usd"))
    holders = "unavailable" if snap.holders is None else f"{snap.holders:,}"
    out.append(_line("Holders", holders, snap, "holders"))
    top10 = ("unavailable" if snap.top10_holder_pct is None
             else f"{snap.top10_holder_pct:.1f}%")
    out.append(_line("Top-10 holder share", top10, snap, "top10_holder_pct"))
    age = "unavailable" if snap.age_days is None else f"{snap.age_days:.0f} days"
    out.append(_line("Token age", age, snap, "age_days"))
    out.append(_line("Price change 24h / 7d / 30d",
                     f"{_pct(snap.change_24h_pct)} / {_pct(snap.change_7d_pct)}"
                     f" / {_pct(snap.change_30d_pct)}",
                     snap, "change_24h_pct"))
    flags = ", ".join(snap.security_flags) if snap.security_flags else "none reported"
    out.append(_line("Security flags", flags, snap, "security_flags"))
    out.append("")

    if snap.comparables:
        out.append("## Comparable tokens")
        out.append("")
        out.append("| Token | Market cap | 24h volume | Source |")
        out.append("|---|---|---|---|")
        for c in snap.comparables:
            out.append(f"| {c.symbol} | {_usd(c.market_cap_usd)} | "
                       f"{_usd(c.volume_24h_usd)} | {c.source} |")
        out.append("")

    out.append("## Risk score (transparent rules)")
    out.append("")
    out.append(f"**{risk.total:.0f} / {risk.max_total:.0f} — {risk.band} risk** "
               "(higher = riskier; missing data scores as uncertainty, "
               "never as safety)")
    out.append("")
    out.append("| Factor | Observed | Points | Rule |")
    out.append("|---|---|---|---|")
    for f in risk.factors:
        out.append(f"| {f.name} | {f.observed} | {f.points:.0f}/{f.max_points:.0f} "
                   f"| {f.rule} |")
    out.append("")
    out.append("## Reading this memo")
    out.append("")
    out.append("- Every figure above names the endpoint/field it came from; "
               "recompute the score from the table to verify it.")
    out.append("- \"Unavailable\" means the source did not provide the value. "
               "The agent never fills gaps with estimates.")
    out.append("- This memo is research assistance, not financial advice.")
    out.append("")
    out.append(f"_{ATTRIBUTION}_")
    out.append("")
    return "\n".join(out)
