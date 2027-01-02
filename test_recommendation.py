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
    ids = [f"PRODUCT-{i}" for i in range(5000)]
    for product_id in ids:
        rs.get_recommendations([product_id])
    assert rs.seen_count() == 128
    assert list(rs._seen_product_ids) == ids[-128:]


def test_session_memory_stabilizes_under_load():
    pad = "x" * 2048  # Reproduce the large session IDs from the incident.
    already_tracing = tracemalloc.is_tracing()
    if not already_tracing:
        tracemalloc.start()
    try:
        for i in range(5500):
            rs.get_recommendations([f"PRODUCT-{i % 20}", f"SKU-{i}", f"SESSION-{i}-{pad}"])
            if i == 499:  # Measure after the history has filled.
                baseline = tracemalloc.get_traced_memory()[0]
        growth = tracemalloc.get_traced_memory()[0] - baseline
    finally:
        if not already_tracing:
            tracemalloc.stop()
    # Allow allocator noise; retaining every session would add over 9 MiB.
    assert growth < 256 * 1024, f"retained {growth} extra bytes after warmup"
