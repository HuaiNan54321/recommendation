"""Regression test for dedupe.py — a response must never list the same
product id twice."""
from __future__ import annotations

import dedupe
import recommendation_server as server


def test_dedupe_preserves_first_spelling_and_order():
    ids = ["Product-2", "PRODUCT-1", "product-2", "Product-1"]
    assert dedupe.dedupe_ids(ids) == ["Product-2", "PRODUCT-1"]


def test_recommendations_merge_overlapping_catalog_and_trending(monkeypatch):
    monkeypatch.setattr(server, "CATALOG", ["PRODUCT-3"])
    monkeypatch.setattr(server, "_TRENDING", ["product-3", "PRODUCT-3", "PRODUCT-7"])
    assert server.get_recommendations([]) == ["PRODUCT-3", "PRODUCT-7"]


def test_dedupe_removes_exact_duplicates():
    out = dedupe.dedupe_ids(["PRODUCT-1", "PRODUCT-1", "PRODUCT-2"])
    assert out == ["PRODUCT-1", "PRODUCT-2"], f"duplicates leaked through: {out}"
