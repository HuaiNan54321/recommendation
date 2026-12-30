"""Regression test for ranking.py — recommendations must be ordered by score,
most popular (highest score) first."""
from __future__ import annotations

import ranking
import recommendation_server as rs


def test_rank_by_score_preserves_input_order_for_ties():
    scored = [("B", 5.0), ("A", 5.0), ("C", 9.0), ("D", 5.0)]
    assert ranking.rank_by_score(scored) == ["C", "B", "A", "D"]


def test_recommendations_return_top_k_after_exclusion():
    assert rs.get_recommendations(["PRODUCT-0"], max_results=2) == [
        "PRODUCT-1", "PRODUCT-2"
    ]


def test_rank_by_score_orders_most_popular_first():
    scored = [("PRODUCT-0", 1.0), ("PRODUCT-1", 9.0), ("PRODUCT-2", 5.0)]
    ordered = ranking.rank_by_score(scored)
    assert ordered == ["PRODUCT-1", "PRODUCT-2", "PRODUCT-0"], (
        f"expected most-popular-first order, got {ordered}"
    )
