"""Regression tests for the recommendation service."""
from __future__ import annotations

import tracemalloc

import recommendation_server as rs


def test_returns_recommendations():
    out = rs.get_recommendations(["PRODUCT-0"], max_results=3)
    assert isinstance(out, list)
    assert len(out) <= 3
    assert "PRODUCT-0" not in out


def test_memory_is_bounded():
    tracing = tracemalloc.is_tracing()
    if not tracing:
        tracemalloc.start()
    try:
        # Warm up the history before measuring retained Python allocations.
        for i in range(1000):
            rs.get_recommendations([f"PRODUCT-{i}"])
        baseline = tracemalloc.get_traced_memory()[0]
        for i in range(1000, 6000):
            rs.get_recommendations([f"PRODUCT-{i}"])
        growth = tracemalloc.get_traced_memory()[0] - baseline
    finally:
        if not tracing:
            tracemalloc.stop()

    assert rs.seen_count() == 128
    assert list(rs._seen_product_ids) == [f"PRODUCT-{i}" for i in range(5872, 6000)]
    # Allow allocator noise, but not retention of 5000 distinct strings.
    assert growth < 64 * 1024
