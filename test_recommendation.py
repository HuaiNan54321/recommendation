"""Regression tests for the recommendation service.

test_memory_is_bounded guards the served-id history: it drives many requests
and asserts the internal tracking structure does NOT grow without bound.
"""
from __future__ import annotations

import tracemalloc

import recommendation_server as rs


def test_returns_recommendations():
    out = rs.get_recommendations(["PRODUCT-0"], max_results=3)
    assert isinstance(out, list)
    assert len(out) <= 3
    assert "PRODUCT-0" not in out


def test_memory_is_bounded():
    for i in range(5000):
        rs.get_recommendations([f"PRODUCT-{i}", f"SKU-{i}"])
    assert rs.seen_count() == 128
    assert list(rs._seen_product_ids) == [
        item for i in range(4936, 5000) for item in (f"PRODUCT-{i}", f"SKU-{i}")
    ]


def test_retained_memory_stabilizes_after_warmup():
    pad = "x" * 256
    tracing = tracemalloc.is_tracing()
    if not tracing:
        tracemalloc.start()
    try:
        for i in range(500):
            rs.get_recommendations([f"SESSION-{i}-{pad}"])
        baseline = tracemalloc.get_traced_memory()[0]
        for i in range(500, 5500):
            rs.get_recommendations([f"SESSION-{i}-{pad}"])
        growth = tracemalloc.get_traced_memory()[0] - baseline
    finally:
        if not tracing:
            tracemalloc.stop()
    # Allow allocator noise, but not the >1 MiB of unique session payloads.
    assert growth < 128 * 1024
