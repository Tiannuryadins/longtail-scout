"""Render README screenshots from the fixture demo output.

Usage: python3 docs/make_screenshots.py
Requires Pillow. The images show fixture-mode output only and say so.
"""
from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BG, FG, ACCENT, MUTED = (13, 17, 23), (230, 237, 243), (63, 185, 80), (139, 148, 158)


def render(lines: list[str], out: Path, title: str) -> None:
    font = ImageFont.truetype(FONT, 17)
    title_font = ImageFont.truetype(FONT, 19)
    width, line_h, pad = 1180, 24, 28
    height = pad * 2 + 34 + line_h * len(lines)
    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)
    d.text((pad, pad), title, font=title_font, fill=ACCENT)
    y = pad + 40
    for line in lines:
        color = MUTED if "source:" in line else FG
        d.text((pad, y), line[:104], font=font, fill=color)
        y += line_h
    img.save(out)
    print(f"wrote {out} ({width}x{height})")


def main() -> None:
    memo = (ROOT / "examples" / "sample-memo.md").read_text(encoding="utf-8")
    lines: list[str] = []
    for raw in memo.splitlines():
        lines.extend(textwrap.wrap(raw, 100) or [""])
    render(["$ python3 -m scout memo --fixture", ""] + lines[:34],
           ROOT / "docs" / "screenshot-memo.png",
           "Longtail Scout — fixture demo (illustrative data)")
    render(["$ python3 -m scout memo --fixture", ""] + lines[34:64],
           ROOT / "docs" / "screenshot-risk-score.png",
           "Longtail Scout — transparent risk score")
    render([
        "$ cp .env.example .env   # add your CoinGecko API key",
        "$ python3 -m scout memo --live --address <solana-mint>",
        "$ python3 -m scout memo --live --coin-id solana",
        "$ python3 -m scout watch add <wallet> <solana-mint>",
        "$ python3 -m scout watch list <wallet>",
        "",
        "Live mode reads COINGECKO_API_KEY from .env.",
        "The key is never printed, logged, or committed.",
        "Missing API fields render as 'unavailable' — never estimated.",
    ], ROOT / "docs" / "screenshot-live-mode.png",
        "Longtail Scout — live mode commands")


if __name__ == "__main__":
    main()
