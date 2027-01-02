"""Regression tests for the recommendation service.

test_memory_is_bounded guards the served-id history: it drives many requests
and asserts the internal tracking structure does NOT grow without bound.
"""
from __future__ import annotations

import recommendation_server as rs


def test_returns_recommendations():
    out = rs.get_recommendations(["PRODUCT-0"], max_results=3)
    assert isinstance(out, list)
    assert len(out) <= 3
    assert "PRODUCT-0" not in out


def test_regressions():
    """Regression tests for deployment issues:
    max_results=1、3、5: verify returned results are non-empty and length equals max_results.
    The bug was candidates[:max(0, max_results - 1)] returning empty list when max_results=1,
    and returning max_results-1 items when max_results=5. This reverted to candidates[:max_results].
    """
    # max_results=1: verify non-empty and length=1
    out = rs.get_recommendations(["PRODUCT-0"], max_results=1)
    assert len(out) == 1, f"max_results=1: expected 1 result, got {len(out)}"

    # max_results=3: verify non-empty and length=3 (keeping trending logic)
    out = rs.get_recommendations(["PRODUCT-0"], max_results=3)
    assert len(out) == 3, f"max_results=3: expected 3 results, got {len(out)}"

    # max_results=5: verify non-empty and length=5 (the bug was max_results-1=4)
    out = rs.get_recommendations(["PRODUCT-0"], max_results=5)
    assert len(out) == 5, f"max_results=5: expected 5 results, got {len(out)}"


def test_memory_is_bounded():
    # reset module state if the fix exposed a way to; otherwise just measure growth
    start = rs.seen_count()
    for i in range(5000):
        rs.get_recommendations([f"PRODUCT-{i % 20}"])
    growth = rs.seen_count() - start
    # A bounded implementation must not accumulate one entry per request.
    # Allow a small cap (e.g. deque maxlen) but reject unbounded growth.
    assert growth < 1000, (
        f"memory appears unbounded: tracking structure grew by {growth} "
        f"entries over 5000 requests (expected a bounded cap)"
    )
