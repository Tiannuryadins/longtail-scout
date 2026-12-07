# Longtail Scout

**A due-diligence agent for long-tail Solana tokens.** Give it a token, and it
writes a short research memo where **every number names its source** — the
CoinGecko endpoint and field it came from — plus a risk score computed from
transparent, published rules that anyone can recompute by hand.

Built for the **Long Tail: AI Agents with Coingecko Data** track
(CoinGecko API × Superteam hackathon on Solana), December 2026.

![Fixture demo memo](docs/screenshot-memo.png)

> The screenshot above is **fixture mode**: a fictional token with
> illustrative numbers, so the demo runs offline with no API key. It is not
> live market data. Live mode (below) produces the same memo from real
> CoinGecko data.

## Why

Long-tail Solana tokens are where due diligence is hardest: thin liquidity,
concentrated holders, young contracts, and dashboards that show numbers
without provenance. Longtail Scout's answer is grounding: no figure appears
in a memo without its source, missing data is reported as "unavailable"
(and scored as uncertainty, never as safety), and the risk score is a
deterministic rule table — not a black box.

## Quick start (no API key)

Requires Python 3.10+. No third-party dependencies.

```bash
git clone <this-repo>
cd longtail-scout
python3 -m scout memo --fixture
```

That prints a full sample memo. A rendered copy lives in
[`examples/sample-memo.md`](examples/sample-memo.md).

## Live mode

1. Get a CoinGecko API key (hackathon participants: claim the free Analyst
   plan through the official hackathon form).
2. Configure your key:

   ```bash
   cp .env.example .env
   # edit .env and set COINGECKO_API_KEY=<your key>
   ```

3. Run a memo for a Solana token mint, or by CoinGecko coin id:

   ```bash
   python3 -m scout memo --live --address <solana-token-mint>
   python3 -m scout memo --live --coin-id solana
   python3 -m scout memo --live --address <solana-token-mint> --out memo.md
   ```

![Live mode commands](docs/screenshot-live-mode.png)

The key is read from `.env` (git-ignored), sent only as the
`x-cg-pro-api-key` header, and never printed or logged. **Never commit
`.env` or share your key.**

## Watchlist (per wallet, read-only)

```bash
python3 -m scout watch add <your-solana-wallet> <solana-token-mint>
python3 -m scout watch list <your-solana-wallet>
```

The wallet address only labels whose watchlist it is (stored locally in
`watchlist.json`). Nothing is signed and no transaction is ever built.

## How Coingecko API is used

CoinGecko data is the core of the product: the memo and the risk score are
computed entirely from it. Live mode calls the CoinGecko API v3
(Analyst plan, `https://pro-api.coingecko.com/api/v3`):

| Endpoint | What it feeds in the memo |
|---|---|
| `GET /coins/{id}` | Price, market cap, FDV, 24h volume, 24h/7d/30d price change, Solana contract address |
| `GET /onchain/networks/solana/tokens/{address}` | Solana token price, market cap, FDV, 24h DEX volume |
| `GET /onchain/networks/solana/tokens/{address}/pools` | DEX pool liquidity (reserve USD summed across the token's Solana pools) |
| `GET /search?query=...` | Resolving a ticker to a coin id |

Every value records its provenance (endpoint + field) at fetch time, and the
memo prints that source next to the figure. Fields an endpoint does not
return stay empty and render as "unavailable" — the agent never estimates,
interpolates, or fabricates market data. Fixture mode is clearly labelled
and uses a fictional token, so sample output can never be mistaken for
live data.

## How Solana is used

- **Solana onchain data is a first-class input**: token and DEX pool data
  come from CoinGecko's onchain endpoints scoped to the `solana` network,
  and pool liquidity across the token's Solana DEX pools drives the
  liquidity factor of the risk score.
- **Address validation**: token mints and wallet addresses are validated as
  base58-encoded 32-byte Solana public keys before any API call
  (`scout/solana.py`).
- **Per-wallet watchlist**: users keep a watchlist keyed by their Solana
  wallet address (read-only; no signing, no transactions).

## Risk score

0–100, higher = riskier, from six published rules: liquidity depth (20),
top-10 holder concentration (20), 24h volume / market cap (15), FDV
overhang (15), token age (10), and security flags (20). The memo prints
each factor's observed value, points, and rule, so the score can be
verified by hand. Missing data scores as uncertainty, never as safety.
Full rules: [`scout/scoring.py`](scout/scoring.py).

![Transparent risk score](docs/screenshot-risk-score.png)

## Tests

Fully offline (fixture data + recorded-shape API payloads, no key needed):

```bash
python3 -m unittest discover -s tests -v
```

## Project layout

```
scout/
  cli.py        command-line interface (memo / watch)
  client.py     CoinGecko API client + defensive parsing
  fixtures.py   fictional fixture token for the offline demo
  memo.py       memo rendering with per-figure sources
  models.py     token snapshot data model with provenance
  scoring.py    transparent rule-based risk score
  solana.py     Solana address validation
  watchlist.py  per-wallet watchlist (read-only)
tests/          offline unit tests
examples/       sample fixture memo
docs/           screenshots + the script that renders them
```

## Attribution

Data by [CoinGecko](https://www.coingecko.com). Memos produced by this
agent carry the same attribution line.

## Disclaimer

Longtail Scout is research assistance, not financial advice. Verify figures
against their named sources before acting on them.

## License

MIT — see [LICENSE](LICENSE).
