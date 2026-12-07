"""Per-wallet watchlist (read-only).

A watchlist is just a local JSON file keyed by a Solana wallet address.
The wallet is never asked to sign anything and no transaction is ever
built; the address only labels whose watchlist this is.
"""
from __future__ import annotations

import json
from pathlib import Path

from .solana import is_valid_solana_address

DEFAULT_PATH = Path("watchlist.json")


def load(path: Path = DEFAULT_PATH) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def add(wallet: str, token_address: str, path: Path = DEFAULT_PATH) -> list[str]:
    if not is_valid_solana_address(wallet):
        raise ValueError(f"Not a valid Solana wallet address: {wallet}")
    if not is_valid_solana_address(token_address):
        raise ValueError(f"Not a valid Solana token address: {token_address}")
    data = load(path)
    entries = data.setdefault(wallet, [])
    if token_address not in entries:
        entries.append(token_address)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return entries


def list_for(wallet: str, path: Path = DEFAULT_PATH) -> list[str]:
    if not is_valid_solana_address(wallet):
        raise ValueError(f"Not a valid Solana wallet address: {wallet}")
    return load(path).get(wallet, [])
