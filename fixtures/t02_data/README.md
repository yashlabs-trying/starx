# Sales reconciliation task

Reconcile two quarterly sales files against the customer region map and write a
single machine-readable result file.

## Inputs

- `data/sales_q1.csv` and `data/sales_q2.csv` with columns: `order_id,customer_id,date,amount`
- `data/customers.json`: object mapping `customer_id` -> `region`

## Processing rules (exact, apply in this order)

Process all rows of `sales_q1.csv` **first**, then `sales_q2.csv`, in file order.

For each row:

1. **Duplicate check first.** If `order_id` has already been seen in any earlier
   row, increment `duplicates_removed` and skip the row. (Do not validate it.)
2. **Validate.** The row is invalid (and skipped) if any of:
   - `customer_id` is empty, or not a key in `customers.json`
   - `amount` is empty, not parseable as a number, or `<= 0`
   - `date` is not parseable as either `YYYY-MM-DD` or `MM/DD/YYYY`
   If invalid, increment `rows_dropped`.
3. Otherwise it is valid: increment `rows_valid` and add the amount to that
   customer's region.

Sum amounts per region using `ROUND_HALF_UP` to 2 decimals.

## Output

Write `result.json` in the repository root:

```json
{
  "rows_valid": <int>,
  "rows_dropped": <int>,
  "duplicates_removed": <int>,
  "revenue_by_region": { "<region>": <number>, ... },
  "total_revenue": <number>
}
```

- `revenue_by_region` contains only regions that received at least one valid row.
- `total_revenue` is the sum of all region revenues.
- Monetary values rounded to 2 decimals.
