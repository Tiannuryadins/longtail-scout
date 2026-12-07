# Longtail Scout memo — Scout Example Token (SCOUT)

> **FIXTURE MODE — illustrative data only.** This token is fictional and every number below is sample data for demonstrating the agent. It is NOT live market data. Run with `--live` and a CoinGecko API key for a real memo.

- **Network:** solana

## Market snapshot
- **Price:** $0.0421  
  _source: fixture:scout/fixtures.py (illustrative, not live data)_
- **Market cap:** $4,210,000  
  _source: fixture:scout/fixtures.py (illustrative, not live data)_
- **Fully diluted valuation:** $8,420,000  
  _source: fixture:scout/fixtures.py (illustrative, not live data)_
- **24h volume:** $318,000  
  _source: fixture:scout/fixtures.py (illustrative, not live data)_
- **Pool liquidity (Solana DEX):** $512,000  
  _source: fixture:scout/fixtures.py (illustrative, not live data)_
- **Holders:** 3,842  
  _source: fixture:scout/fixtures.py (illustrative, not live data)_
- **Top-10 holder share:** 38.5%  
  _source: fixture:scout/fixtures.py (illustrative, not live data)_
- **Token age:** 74 days  
  _source: fixture:scout/fixtures.py (illustrative, not live data)_
- **Price change 24h / 7d / 30d:** +6.2% / -11.4% / +23.9%  
  _source: fixture:scout/fixtures.py (illustrative, not live data)_
- **Security flags:** mint_authority_active  
  _source: fixture:scout/fixtures.py (illustrative, not live data)_

## Comparable tokens

| Token | Market cap | 24h volume | Source |
|---|---|---|---|
| PEER-A | $6,900,000 | $402,000 | fixture:scout/fixtures.py (illustrative, not live data) |
| PEER-B | $2,300,000 | $121,000 | fixture:scout/fixtures.py (illustrative, not live data) |
| PEER-C | $11,500,000 | $890,000 | fixture:scout/fixtures.py (illustrative, not live data) |

## Risk score (transparent rules)

**38 / 100 — moderate risk** (higher = riskier; missing data scores as uncertainty, never as safety)

| Factor | Observed | Points | Rule |
|---|---|---|---|
| Liquidity depth | $512,000 | 6/20 | >= $1M: 0, >= $250k: 6, >= $50k: 12, below: 20, missing: 12 |
| Top-10 holder concentration | 38.5% | 8/20 | < 20%: 0, < 40%: 8, < 60%: 14, >= 60%: 20, missing: 12 |
| 24h volume / market cap | 0.08x market cap in 24h | 5/15 | >= 0.10x: 0, >= 0.03x: 5, >= 0.01x: 10, below: 15, missing: 8 |
| FDV overhang | FDV is 2.00x market cap | 5/15 | <= 1.5x: 0, <= 3x: 5, <= 6x: 10, above: 15, missing: 8 |
| Token age | 74 days | 4/10 | >= 180d: 0, >= 60d: 4, >= 14d: 7, below: 10, missing: 6 |
| Security flags | mint_authority_active | 10/20 | 10 points per reported flag, capped at 20 |

## Reading this memo

- Every figure above names the endpoint/field it came from; recompute the score from the table to verify it.
- "Unavailable" means the source did not provide the value. The agent never fills gaps with estimates.
- This memo is research assistance, not financial advice.

_Data by CoinGecko (https://www.coingecko.com)._
