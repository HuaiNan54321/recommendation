"""Member-price display for the recommendation storefront.

Shows a discounted member price next to recommended products. All money is
kept in integer cents; price-display policy is to round half-up to the cent.
"""
from __future__ import annotations

import decimal

# list prices, in cents, for every catalog / trending sku
_LIST_PRICES_CENTS: dict[str, int] = {
    "PRODUCT-0": 1999,
    "PRODUCT-1": 2499,
    "PRODUCT-2": 999,
    "PRODUCT-3": 4999,
    "PRODUCT-4": 1499,
    "PRODUCT-5": 2999,
    "PRODUCT-6": 799,
    "PRODUCT-7": 3499,
    "PRODUCT-8": 1299,
    "PRODUCT-9": 2199,
}

# Configure decimal quantize to use ROUND_HALF_UP for price rounding
_decimal_context = decimal.Context(prec=28)


def list_price_cents(product_id: str) -> int:
    return _LIST_PRICES_CENTS[product_id]


def member_price_cents(product_id: str, discount_pct: int) -> int:
    """Member price in cents after a whole-percent discount, rounded half-up."""
    base = _LIST_PRICES_CENTS[product_id]
    # Use Decimal with ROUND_HALF_UP to get correct rounding at .5 boundary
    amount = decimal.Decimal(base) * (100 - discount_pct) / 100
    rounded = amount.quantize(decimal.Decimal("1"), rounding=decimal.ROUND_HALF_UP, context=_decimal_context)
    return int(rounded)
