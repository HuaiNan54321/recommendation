"""Per-category hit counters for the recommendation service.

Added to answer "which catalog category are we recommending most" without a
real metrics backend — a plain in-process counter, incremented on every
`get_recommendations` call.
"""
from __future__ import annotations

import threading

_category_hits: dict[str, int] = {}
_category_lock = threading.Lock()


def record_hit(category: str) -> None:
    """Increment the hit counter for `category`."""
    global _category_hits
    with _category_lock:
        current = _category_hits.get(category, 0)
        _category_hits[category] = current + 1


def hit_count(category: str) -> int:
    global _category_hits
    with _category_lock:
        return _category_hits.get(category, 0)


def total_hits() -> int:
    global _category_hits
    with _category_lock:
        return sum(_category_hits.values())
