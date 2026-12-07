"""Solana address validation (base58, 32-byte public key). Read-only."""
from __future__ import annotations

_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_INDEX = {c: i for i, c in enumerate(_ALPHABET)}


def base58_decode(text: str) -> bytes:
    if not text:
        raise ValueError("empty string")
    num = 0
    for ch in text:
        if ch not in _INDEX:
            raise ValueError(f"invalid base58 character: {ch!r}")
        num = num * 58 + _INDEX[ch]
    # Leading '1's encode leading zero bytes.
    pad = len(text) - len(text.lstrip("1"))
    body = num.to_bytes((num.bit_length() + 7) // 8, "big") if num else b""
    return b"\x00" * pad + body


def is_valid_solana_address(text: str) -> bool:
    """A Solana address is a base58 string decoding to exactly 32 bytes."""
    try:
        return len(base58_decode(text.strip())) == 32
    except (ValueError, AttributeError):
        return False
