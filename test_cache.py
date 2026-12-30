"""Regression test for cache.py — entries must expire after their TTL, and
still be served while fresh."""
from __future__ import annotations

import time

from unittest.mock import Mock

import cache
import recommendation_server as rs


def test_entry_expires_after_ttl():
    c = cache.TTLCache()
    c.set("trending", ["PRODUCT-0"], ttl_seconds=0.05)
    time.sleep(0.1)
    assert c.get("trending") is None, "cache entry outlived its TTL (stale data served)"


def test_entry_fresh_within_ttl():
    c = cache.TTLCache()
    c.set("trending", ["PRODUCT-0"], ttl_seconds=5)
    assert c.get("trending") == ["PRODUCT-0"]


def test_trending_reloads_after_60_seconds(monkeypatch):
    clock = Mock()
    monkeypatch.setattr(cache, "time", clock)
    monkeypatch.setattr(rs, "_trending_cache", cache.TTLCache())
    monkeypatch.setattr(rs, "_TRENDING", ["PRODUCT-0"])

    def trending_at(seconds):
        clock.time.return_value = seconds
        handler = Mock(path="/trending")
        rs._Handler.do_GET(handler)
        return handler._json.call_args.args[0]["trending"]

    assert trending_at(0) == ["PRODUCT-0"]
    rs._TRENDING[:] = ["PRODUCT-1"]
    assert trending_at(59) == ["PRODUCT-0"]
    assert trending_at(60) == ["PRODUCT-1"]
