"""Popularity ranking for recommendation candidates.

Added to surface the most-popular products first instead of an arbitrary
catalog order. `rank_by_score` takes a list of (product_id, score) pairs and
returns the product ids ordered by score, most popular (highest score) first.
"""
from __future__ import annotations


def rank_by_score(scored_candidates: list[tuple[str, float]]) -> list[str]:
    """Return candidate product ids ordered by score, highest (most popular) first.

    Fixes ZeroDivisionError when span == 0 (single candidate or all same scores).
    When span is 0, we fall back to original score-based sorting without normalization.
    """
    if len(scored_candidates) <= 1:
        # Single candidate or empty list: return directly sorted by score desc
        return [product_id for product_id, _ in sorted(scored_candidates, key=lambda x: x[1], reverse=True)]

    scores = [score for _, score in scored_candidates]
    min_score = min(scores)
    max_score = max(scores)
    span = max_score - min_score

    if span == 0:
        # All scores are the same: return sorted by score desc (stable ordering)
        return [product_id for product_id, _ in sorted(scored_candidates, key=lambda x: x[1], reverse=True)]

    # Normalize scores and sort by normalized score descending
    normalized_pairs = [(pid, score - min_score) for pid, score in scored_candidates]
    ordered = sorted(normalized_pairs, key=lambda pair: pair[1], reverse=True)
    return [product_id for product_id, _ in ordered]
