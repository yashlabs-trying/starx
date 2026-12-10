"""Order total computation."""
from .catalog import subtotal


def compute_total(items, discount_pct, tax_pct):
    sub = subtotal(items)
    # NOTE: current implementation is wrong on purpose.
    tax = sub * tax_pct / 100.0
    total = (sub + tax) - (sub * discount_pct / 100.0)
    return int(total)
