from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterator

import requests

from gamma_feed.models import Market

DEFAULT_BASE = "https://gamma-api.polymarket.com"
DEFAULT_TIMEOUT = 30


class GammaClient:
    """Thin client for Polymarket's public Gamma API."""

    def __init__(
        self,
        base_url: str = DEFAULT_BASE,
        timeout: int = DEFAULT_TIMEOUT,
        session: requests.Session | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.setdefault("User-Agent", "gamma-feed/1.0")

    def fetch_markets(
        self,
        *,
        limit: int = 100,
        active: bool | None = True,
        offset: int = 0,
        extra_params: dict[str, Any] | None = None,
    ) -> list[Market]:
        params: dict[str, Any] = {"limit": limit, "offset": offset}
        if active is not None:
            params["active"] = str(active).lower()
        if extra_params:
            params.update(extra_params)

        response = self.session.get(
            f"{self.base_url}/markets",
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, list):
            raise ValueError("unexpected API response: expected a JSON array")

        return [Market.from_api(row) for row in payload]

    def iter_markets(
        self,
        *,
        page_size: int = 100,
        max_pages: int = 10,
        active: bool | None = True,
    ) -> Iterator[Market]:
        for page in range(max_pages):
            batch = self.fetch_markets(
                limit=page_size,
                offset=page * page_size,
                active=active,
            )
            if not batch:
                break
            yield from batch
            if len(batch) < page_size:
                break

    def export_csv(self, markets: list[Market], path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=[
                    "id",
                    "question",
                    "slug",
                    "category",
                    "volume",
                    "liquidity",
                    "active",
                    "closed",
                ],
            )
            writer.writeheader()
            for market in markets:
                writer.writerow(
                    {
                        "id": market.id,
                        "question": market.question,
                        "slug": market.slug,
                        "category": market.category,
                        "volume": market.volume,
                        "liquidity": market.liquidity,
                        "active": market.active,
                        "closed": market.closed,
                    }
                )

    def export_json(self, markets: list[Market], path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = [
            {
                "id": m.id,
                "question": m.question,
                "slug": m.slug,
                "category": m.category,
                "volume": m.volume,
                "liquidity": m.liquidity,
                "active": m.active,
                "closed": m.closed,
                "outcomes": m.outcomes,
                "outcome_prices": m.outcome_prices,
            }
            for m in markets
        ]
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
