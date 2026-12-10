# inventory (pricing library)

A tiny library that computes order totals.

## Public API

`inventory.pricing.compute_total(items, discount_pct, tax_pct)`

- `items`: list of `(price_cents: int, qty: int)` tuples
- `discount_pct`: percentage discount, applied to the subtotal
- `tax_pct`: percentage tax, applied **after** the discount
- returns an `int` number of cents

## Required calculation order (exact)

1. `subtotal = sum(price_cents * qty for each item)`
2. `discount_amount = subtotal * discount_pct / 100`
3. `taxable = subtotal - discount_amount`
4. `tax_amount = taxable * tax_pct / 100`
5. `total = taxable + tax_amount`
6. round `total` to the nearest whole cent using **ROUND_HALF_UP**, return as `int`

Discount applies to the subtotal, and tax is computed on the *discounted* amount,
never on the original subtotal.

## Worked examples

- `items=[(1000, 2)], discount=10, tax=20`
  subtotal=2000, discount=200, taxable=1800, tax=360, total=2160
- `items=[(999, 1)], discount=0, tax=7.5`
  subtotal=999, tax=74.925, total=1073.925 -> 1074
- `items=[(5000, 3)], discount=25, tax=10`
  subtotal=15000, discount=3750, taxable=11250, tax=1125, total=12375

The test suite currently fails. Make it pass without changing the tests.
