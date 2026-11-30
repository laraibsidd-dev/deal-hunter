"""Shared eligibility rules for the steal-deal shortlist and alert worker."""
from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta

STEAL_MIN_SCORE = 8
STEAL_VERDICT = "BUY"
SALE_TITLE = re.compile(
    r"(?i)\b(?:wts|selling|for sale|want to sell)\b|\bfs\s*:|\[\s*(?:fs|sale|sell)\s*\]|\[h\].+\[w\]"
)
_BUYING_TITLE = re.compile(r"(?i)\b(?:wtb|buying|want to buy)\b|\[\s*buy\s*\]")
BUYING_TITLE_PATTERN = _BUYING_TITLE.pattern


def is_seller_title(title: str) -> bool:
    return SALE_TITLE.search(title) is not None and _BUYING_TITLE.search(title) is None


def steal_cutoff() -> datetime:
    return datetime.now(UTC) - timedelta(days=3)


def is_recent_offer(source: str, category: str, title: str, confirmed_at: datetime, cutoff: datetime) -> bool:
    if confirmed_at.tzinfo is None:
        confirmed_at = confirmed_at.replace(tzinfo=UTC)
    return confirmed_at >= cutoff and (is_seller_title(title) or (source == "techenclave" and category == "sell"))
