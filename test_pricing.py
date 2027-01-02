"""Regression tests for catalog pricing, price responses and member discounts."""
from __future__ import annotations

import json
from http.client import HTTPConnection
from http.server import HTTPServer
from threading import Thread

import pytest

import pricing
import recommendation_server as server


def test_catalog_prices_are_complete():
    for sku in server.CATALOG:
        price = pricing.list_price_cents(sku)
        assert price > 0, sku
        assert pricing.member_price_cents(sku, 0) == price


@pytest.mark.parametrize('sku', ['PRODUCT-10', 'PRODUCT-11', 'UNKNOWN'])
def test_missing_price_lookup(sku, monkeypatch):
    monkeypatch.delitem(pricing._LIST_PRICES_CENTS, sku, raising=False)
    with pytest.raises(pricing.PriceUnavailable):
        pricing.list_price_cents(sku)
    with pytest.raises(pricing.PriceUnavailable):
        pricing.member_price_cents(sku, 20)


def get_price(sku):
    with HTTPServer(('127.0.0.1', 0), server._Handler) as httpd:
        conn = HTTPConnection(*httpd.server_address, timeout=3)
        thread = Thread(target=httpd.handle_request)
        thread.start()
        try:
            conn.request('GET', f'/price/{sku}/20')
            response = conn.getresponse()
            return response.status, json.load(response)
        finally:
            conn.close()
            thread.join()


@pytest.mark.parametrize('sku', ['PRODUCT-10', 'PRODUCT-11'])
def test_catalog_item_without_price(sku, monkeypatch):
    monkeypatch.setattr(server, 'CATALOG', [f'PRODUCT-{i}' for i in range(12)])
    monkeypatch.delitem(pricing._LIST_PRICES_CENTS, sku, raising=False)
    assert get_price(sku) == (503, {'error': 'price_unavailable', 'product_id': sku})


def test_unknown_product():
    assert get_price('UNKNOWN') == (404, {'error': 'unknown_product', 'product_id': 'UNKNOWN'})


def test_existing_price():
    assert get_price('PRODUCT-0') == (200, {
        'product_id': 'PRODUCT-0', 'list_price_cents': 1999, 'member_price_cents': 1599,
    })


def test_member_price_rounds_half_up():
    # 999 * (100 - 50) / 100 = 499.5 cents -> policy: round half-up -> 500
    got = pricing.member_price_cents("PRODUCT-2", 50)
    assert got == 500, f"member price must round half-up (expected 500, got {got})"


def test_member_price_when_no_rounding_is_needed():
    # 1999 * (100 - 10) / 100 = 1799.1 cents -> 1799 either way
    assert pricing.member_price_cents("PRODUCT-0", 10) == 1799
