#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from gamma_feed import GammaClient


def main() -> int:
    parser = argparse.ArgumentParser(description="Export Polymarket Gamma markets")
    parser.add_argument("--limit", type=int, default=200, help="Max markets to fetch")
    parser.add_argument("--csv", type=Path, default=Path("markets.csv"))
    parser.add_argument("--json", type=Path, default=None)
    parser.add_argument("--include-closed", action="store_true")
    args = parser.parse_args()

    client = GammaClient()
    markets = list(
        client.iter_markets(
            page_size=min(100, args.limit),
            max_pages=max(1, (args.limit + 99) // 100),
            active=None if args.include_closed else True,
        )
    )[: args.limit]

    client.export_csv(markets, args.csv)
    print(f"wrote {len(markets)} markets → {args.csv}")

    if args.json:
        client.export_json(markets, args.json)
        print(f"wrote {args.json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
