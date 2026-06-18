from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class Market:
    id: str
    question: str
    slug: str
    category: str
    volume: float | None
    liquidity: float | None
    active: bool
    closed: bool
    outcomes: str | None
    outcome_prices: str | None

    @classmethod
    def from_api(cls, row: dict[str, Any]) -> Market:
        return cls(
            id=str(row.get("id", "")),
            question=str(row.get("question", "")),
            slug=str(row.get("slug", "")),
            category=str(row.get("category", "") or ""),
            volume=_num(row.get("volumeNum")),
            liquidity=_num(row.get("liquidityNum")),
            active=bool(row.get("active", False)),
            closed=bool(row.get("closed", False)),
            outcomes=_json_field(row.get("outcomes")),
            outcome_prices=_json_field(row.get("outcomePrices")),
        )


def _num(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _json_field(value: Any) -> str | None:
    if value is None:
        return None
    return str(value)
