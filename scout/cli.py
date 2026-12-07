"""Longtail Scout CLI.

Examples:
  python3 -m scout memo --fixture                 # offline demo, no key
  python3 -m scout memo --live --coin-id solana   # live, needs .env key
  python3 -m scout memo --live --address <mint>   # live Solana token
  python3 -m scout watch add <wallet> <mint>
  python3 -m scout watch list <wallet>
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .client import CoinGeckoClient, CoinGeckoError
from .fixtures import fixture_snapshot
from .memo import render_memo
from . import watchlist


def load_dotenv(path: Path = Path(".env")) -> None:
    """Minimal .env loader: KEY=value lines, never overrides real env."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="longtail-scout",
        description="Due-diligence memos for Solana tokens, grounded in "
                    "CoinGecko data. Every number names its source.")
    sub = p.add_subparsers(dest="command", required=True)

    memo = sub.add_parser("memo", help="Write a due-diligence memo")
    mode = memo.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fixture", action="store_true",
                      help="offline demo with illustrative fixture data (no key)")
    mode.add_argument("--live", action="store_true",
                      help="live CoinGecko data (needs COINGECKO_API_KEY in .env)")
    memo.add_argument("--coin-id", help="CoinGecko coin id, e.g. solana")
    memo.add_argument("--address", help="Solana token mint address")
    memo.add_argument("--out", help="write memo to this file instead of stdout")

    watch = sub.add_parser("watch", help="Per-wallet watchlist (read-only)")
    watch_sub = watch.add_subparsers(dest="watch_command", required=True)
    w_add = watch_sub.add_parser("add", help="add a token mint to a wallet watchlist")
    w_add.add_argument("wallet")
    w_add.add_argument("token_address")
    w_list = watch_sub.add_parser("list", help="list a wallet watchlist")
    w_list.add_argument("wallet")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    load_dotenv()
    try:
        if args.command == "memo":
            if args.fixture:
                snap = fixture_snapshot()
            else:
                client = CoinGeckoClient()
                if args.address:
                    snap = client.snapshot_by_solana_address(args.address)
                elif args.coin_id:
                    snap = client.snapshot_by_coin_id(args.coin_id)
                else:
                    print("error: --live needs --coin-id or --address",
                          file=sys.stderr)
                    return 2
            text = render_memo(snap)
            if args.out:
                Path(args.out).write_text(text, encoding="utf-8")
                print(f"memo written to {args.out}")
            else:
                print(text)
            return 0
        if args.command == "watch":
            if args.watch_command == "add":
                entries = watchlist.add(args.wallet, args.token_address)
                print(f"watchlist for {args.wallet}: {len(entries)} token(s)")
            else:
                for addr in watchlist.list_for(args.wallet):
                    print(addr)
            return 0
    except (CoinGeckoError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
