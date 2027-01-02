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


def test_memory_is_bounded():
    for i in range(5000):
        session = f"SESSION-{i}-{'x' * 256}"
        out = rs.get_recommendations(["PRODUCT-0", "PRODUCT-3", session])
        assert sorted(out) == ["PRODUCT-1", "PRODUCT-2", "PRODUCT-7"]
        assert rs.seen_count() <= 128

    assert rs.seen_count() == 128
    assert rs._seen_product_ids[-1] == session
