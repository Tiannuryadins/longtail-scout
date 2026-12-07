"""Tests run fully offline: fixture data + fake transport payloads."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scout import watchlist
from scout.cli import main
from scout.client import CoinGeckoClient, CoinGeckoError
from scout.fixtures import fixture_snapshot
from scout.memo import render_memo
from scout.models import TokenSnapshot
from scout.scoring import score
from scout.solana import is_valid_solana_address

# A real-format Solana address (wrapped SOL mint) used only as a string.
WSOL = "So11111111111111111111111111111111111111112"


class TestSolanaAddress(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(is_valid_solana_address(WSOL))

    def test_invalid(self):
        for bad in ["", "hello", "0OIl-not-base58", WSOL + "1111", "1111"]:
            self.assertFalse(is_valid_solana_address(bad), bad)


class TestScoring(unittest.TestCase):
    def test_fixture_score_is_deterministic(self):
        a, b = score(fixture_snapshot()), score(fixture_snapshot())
        self.assertEqual(a.total, b.total)
        self.assertEqual(a.max_total, 100)
        self.assertEqual(a.total, sum(f.points for f in a.factors))

    def test_missing_data_scores_as_uncertainty_not_safety(self):
        empty = TokenSnapshot(name="X", symbol="X")
        result = score(empty)
        # Every factor except security flags charges for missing data.
        self.assertGreater(result.total, 40)
        for f in result.factors:
            if f.name != "Security flags":
                self.assertIn("unavailable", f.observed)

    def test_healthy_token_scores_low(self):
        snap = TokenSnapshot(
            name="H", symbol="H", liquidity_usd=5_000_000, top10_holder_pct=10,
            volume_24h_usd=2_000_000, market_cap_usd=10_000_000,
            fdv_usd=11_000_000, age_days=400, security_flags=[])
        self.assertEqual(score(snap).total, 0)
        self.assertEqual(score(snap).band, "lower")

    def test_security_flags_capped(self):
        snap = TokenSnapshot(name="X", symbol="X",
                             security_flags=["a", "b", "c", "d"])
        factor = [f for f in score(snap).factors
                  if f.name == "Security flags"][0]
        self.assertEqual(factor.points, 20)


class TestMemo(unittest.TestCase):
    def test_fixture_memo_is_labelled_and_grounded(self):
        memo = render_memo(fixture_snapshot())
        self.assertIn("FIXTURE MODE", memo)
        self.assertIn("NOT live market data", memo)
        self.assertIn("Data by CoinGecko", memo)
        # Every snapshot figure carries a source line.
        self.assertGreaterEqual(memo.count("_source:"), 8)
        self.assertIn("Risk score", memo)
        self.assertIn("not financial advice", memo)

    def test_missing_values_render_unavailable(self):
        memo = render_memo(TokenSnapshot(name="X", symbol="X", mode="live"))
        self.assertIn("unavailable", memo)


class TestClientParsing(unittest.TestCase):
    def test_coin_payload(self):
        payload = {
            "name": "Solana", "symbol": "sol",
            "platforms": {"solana": WSOL},
            "market_data": {
                "current_price": {"usd": 150.0},
                "market_cap": {"usd": 70_000_000_000},
                "fully_diluted_valuation": {"usd": 90_000_000_000},
                "total_volume": {"usd": 3_000_000_000},
                "price_change_percentage_24h": 2.5,
                "price_change_percentage_7d": -1.0,
                "price_change_percentage_30d": 10.0,
            },
        }
        seen = {}

        def transport(url, headers):
            seen["url"] = url
            seen["headers"] = headers
            return payload

        client = CoinGeckoClient(api_key="test-key", transport=transport)
        snap = client.snapshot_by_coin_id("solana")
        self.assertEqual(snap.mode, "live")
        self.assertEqual(snap.price_usd, 150.0)
        self.assertEqual(snap.token_address, WSOL)
        self.assertIn("/coins/solana", seen["url"])
        self.assertEqual(seen["headers"]["x-cg-pro-api-key"], "test-key")
        self.assertIn("coingecko:GET /coins/solana", snap.sources["price_usd"])
        # Fields the endpoint does not provide stay None, never invented.
        self.assertIsNone(snap.holders)
        self.assertIsNone(snap.liquidity_usd)

    def test_onchain_payload_sums_pool_liquidity(self):
        token = {"data": {"attributes": {
            "name": "Example", "symbol": "EX", "price_usd": "0.5",
            "market_cap_usd": "1000000", "fdv_usd": "2000000",
            "volume_usd": {"h24": "50000"}}}}
        pools = {"data": [
            {"attributes": {"reserve_in_usd": "300000"}},
            {"attributes": {"reserve_in_usd": "200000"}},
            {"attributes": {}},
        ]}

        def transport(url, headers):
            return pools if url.endswith("/pools") else token

        client = CoinGeckoClient(api_key="test-key", transport=transport)
        snap = client.snapshot_by_solana_address(WSOL)
        self.assertEqual(snap.liquidity_usd, 500_000)
        self.assertIn("summed over 2 pool(s)", snap.sources["liquidity_usd"])

    def test_missing_key_fails_clearly(self):
        client = CoinGeckoClient(api_key="", transport=lambda u, h: {})
        with self.assertRaises(CoinGeckoError) as ctx:
            client.snapshot_by_coin_id("solana")
        self.assertIn("COINGECKO_API_KEY is not set", str(ctx.exception))

    def test_invalid_address_rejected_before_any_call(self):
        calls = []
        client = CoinGeckoClient(
            api_key="test-key",
            transport=lambda u, h: calls.append(u) or {})
        with self.assertRaises(CoinGeckoError):
            client.snapshot_by_solana_address("not-an-address")
        self.assertEqual(calls, [])


class TestWatchlist(unittest.TestCase):
    def test_add_and_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "watchlist.json"
            entries = watchlist.add(WSOL, WSOL, path)
            self.assertEqual(entries, [WSOL])
            # Adding twice does not duplicate.
            watchlist.add(WSOL, WSOL, path)
            self.assertEqual(watchlist.list_for(WSOL, path), [WSOL])
            json.loads(path.read_text())  # valid JSON on disk

    def test_invalid_wallet_rejected(self):
        with self.assertRaises(ValueError):
            watchlist.add("nope", WSOL, Path("/tmp/never-written.json"))


class TestCli(unittest.TestCase):
    def test_fixture_demo_runs_without_key(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["memo", "--fixture"])
        self.assertEqual(code, 0)
        self.assertIn("FIXTURE MODE", buf.getvalue())

    def test_live_without_target_is_usage_error(self):
        self.assertEqual(main(["memo", "--live"]), 2)


if __name__ == "__main__":
    unittest.main()
