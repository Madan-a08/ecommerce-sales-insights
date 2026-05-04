"""
Generate synthetic e-commerce transactions (>= 1000 rows) for the dashboard.
Introduces realistic quirks (category casing, occasional blanks) for cleaning demos.
"""
from __future__ import annotations

import random
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT = DATA_DIR / "transactions.csv"

CATEGORIES_RAW = [
    "electronics",
    "Electronics",
    "fashion",
    "HOME",
    "sports",
    "books",
    "beauty",
    "toys",
    "grocery",
    "",
]


def main() -> None:
    random.seed(42)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    start = date(2024, 1, 1)
    end = date(2025, 6, 30)
    span = (end - start).days

    rows: list[dict] = []
    order_seq = 1000
    n = 1500

    for i in range(n):
        d = start + timedelta(days=random.randint(0, span))
        customer_id = f"C{random.randint(1, 400):04d}"
        product_id = f"P{random.randint(1, 120):04d}"
        category = random.choice(CATEGORIES_RAW)

        qty = random.choices([1, 1, 1, 2, 3, 5], weights=[40, 30, 10, 10, 7, 3])[0]
        unit = round(random.uniform(4.99, 499.99), 2)
        total = round(qty * unit, 2)

        # Simulate ~4% inconsistent totals for cleaning logic
        if random.random() < 0.04:
            total = round(total * random.choice([0.0, 0.5, 1.5]), 2)

        rows.append(
            {
                "order_id": f"ORD-{order_seq + i // 3}",
                "customer_id": customer_id,
                "product_id": product_id,
                "order_date": d.isoformat(),
                "product_category": category if category else pd.NA,
                "quantity": qty,
                "unit_price": unit,
                "total_price": total,
            }
        )

    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT, index=False)
    print(f"Wrote {len(df)} rows to {OUTPUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
