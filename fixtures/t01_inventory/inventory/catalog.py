"""Catalog helpers."""


def subtotal(items):
    """Return the un-discounted subtotal in cents."""
    return sum(int(price) * int(qty) for price, qty in items)
