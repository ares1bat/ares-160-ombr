#!/usr/bin/env python3
"""Write bot-walled external URLs for the second lychee pass.

lychee 0.24 cannot accept HTTP 403 per host. The external-links job therefore
checks ordinary URLs with the strict accept list, then re-checks government
``.gov.ua`` hosts, the Google Maps search URL, and bot-walled news hosts
with 403 allowed.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = (
    "index.html",
    "vakansii.html",
    "news.html",
    "news/index.html",
    "news/2026-12-24.html",
    "news/2026-12-26.html",
    "news/2026-12-28.html",
    "news/2026-12-30.html",
    "news/2027-01-02.html",
    "szch.html",
    "abroad.html",
    "privacy.html",
    "404.html",
)
_URL = re.compile(r"""https?://[^\s"'<>]+""")
_PROTECTED = re.compile(
    r"(?:^|\.)gov\.ua(?:[:/?#]|$)|google\.com/maps|censor\.net",
    re.IGNORECASE,
)


def collect(root: Path) -> list[str]:
    found: set[str] = set()
    for name in PAGES:
        text = (root / name).read_text(encoding="utf-8").replace("&amp;", "&")
        for raw in _URL.findall(text):
            url = raw.rstrip(").,;")
            if _PROTECTED.search(url):
                found.add(url)
    return sorted(found)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, default=ROOT / "protected-links.txt")
    args = parser.parse_args(argv)
    urls = collect(args.root.resolve())
    if not urls:
        print("no protected links found", file=sys.stderr)
        return 1
    args.output.write_text("\n".join(urls) + "\n", encoding="utf-8")
    print(f"wrote {len(urls)} protected URL(s) to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
