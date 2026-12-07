# Longtail Scout memo — Solana (SOL)

> Live data fetched at 2026-12-06 02:09 (UTC).

- **Network:** solana
- **CoinGecko coin id:** `solana`

## Market snapshot
- **Price:** $59  
  _source: coingecko:GET /coins/solana market_data_
- **Market cap:** $35,028,686,167  
  _source: coingecko:GET /coins/solana market_data_
- **Fully diluted valuation:** $37,728,761,845  
  _source: coingecko:GET /coins/solana market_data_
- **24h volume:** $7,301,470,419  
  _source: coingecko:GET /coins/solana market_data_
- **Pool liquidity (Solana DEX):** unavailable  
  _source: source not recorded_
- **Holders:** unavailable  
  _source: source not recorded_
- **Top-10 holder share:** unavailable  
  _source: source not recorded_
- **Token age:** unavailable  
  _source: source not recorded_
- **Price change 24h / 7d / 30d:** +6.4% / -16.2% / -34.4%  
  _source: coingecko:GET /coins/solana market_data_
- **Security flags:** none reported  
  _source: source not recorded_

## Risk score (transparent rules)

**30 / 100 — moderate risk** (higher = riskier; missing data scores as uncertainty, never as safety)

| Factor | Observed | Points | Rule |
|---|---|---|---|
| Liquidity depth | unavailable (scored as uncertainty) | 12/20 | >= $1M: 0, >= $250k: 6, >= $50k: 12, below: 20, missing: 12 |
| Top-10 holder concentration | unavailable (scored as uncertainty) | 12/20 | < 20%: 0, < 40%: 8, < 60%: 14, >= 60%: 20, missing: 12 |
| 24h volume / market cap | 0.21x market cap in 24h | 0/15 | >= 0.10x: 0, >= 0.03x: 5, >= 0.01x: 10, below: 15, missing: 8 |
| FDV overhang | FDV is 1.08x market cap | 0/15 | <= 1.5x: 0, <= 3x: 5, <= 6x: 10, above: 15, missing: 8 |
| Token age | unavailable (scored as uncertainty) | 6/10 | >= 180d: 0, >= 60d: 4, >= 14d: 7, below: 10, missing: 6 |
| Security flags | none reported | 0/20 | 10 points per reported flag, capped at 20 |

## Reading this memo

- Every figure above names the endpoint/field it came from; recompute the score from the table to verify it.
- "Unavailable" means the source did not provide the value. The agent never fills gaps with estimates.
- This memo is research assistance, not financial advice.

_Data by CoinGecko (https://www.coingecko.com)._
