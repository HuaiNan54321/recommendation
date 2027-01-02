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
    pad = "x" * 2048
    tracing = tracemalloc.is_tracing()
    if not tracing:
        tracemalloc.start()
    try:
        for i in range(5000):
            rs.get_recommendations([f"PRODUCT-{i % 20}", f"SKU-{i}", f"SESSION-{i}-{pad}"])
            if i == 999:  # Measure retained allocations after warm-up.
                baseline = tracemalloc.get_traced_memory()[0]
        growth = tracemalloc.get_traced_memory()[0] - baseline
    finally:
        if not tracing:
            tracemalloc.stop()

    assert rs.seen_count() == 128
    assert rs._seen_product_ids[-1] == "SKU-4999"
    assert not any(pid.startswith("SESSION-") for pid in rs._seen_product_ids)
    assert growth < 256 * 1024
