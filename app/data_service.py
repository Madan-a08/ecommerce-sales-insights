"""Load and clean transaction data."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from config import TRANSACTIONS_CSV

_CATEGORY_MAP = {
    "electronics": "Electronics",
    "electronic": "Electronics",
    "fashion": "Fashion",
    "home": "Home & Garden",
    "home & garden": "Home & Garden",
    "sports": "Sports",
    "books": "Books",
    "beauty": "Beauty",
    "toys": "Toys",
    "grocery": "Grocery",
}


def _standardize_category(raw: str) -> str:
    if pd.isna(raw) or str(raw).strip() == "":
        return "Uncategorized"
    key = str(raw).strip().lower()
    return _CATEGORY_MAP.get(key, str(raw).strip().title())


def load_transactions(csv_path: Path | None = None) -> pd.DataFrame:
    path = csv_path or TRANSACTIONS_CSV
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {path}. Run: python scripts/generate_dataset.py"
        )

    df = pd.read_csv(path)

    # Coerce types and clean
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df = df.dropna(subset=["order_date"])

    for col in ("quantity", "unit_price", "total_price"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Recalculate total_price when missing or inconsistent
    mask_bad = df["total_price"].isna() | (df["total_price"] <= 0)
    df.loc[mask_bad, "total_price"] = (
        df.loc[mask_bad, "quantity"].fillna(0) * df.loc[mask_bad, "unit_price"].fillna(0)
    )

    df["quantity"] = df["quantity"].fillna(0).clip(lower=0)
    df["unit_price"] = df["unit_price"].fillna(0).clip(lower=0)

    df["product_category"] = df["product_category"].apply(_standardize_category)

    df["order_id"] = df["order_id"].astype(str)
    df["customer_id"] = df["customer_id"].astype(str)
    df["product_id"] = df["product_id"].astype(str)

    return df.reset_index(drop=True)


_cached_df: pd.DataFrame | None = None


def get_dataframe(force_reload: bool = False) -> pd.DataFrame:
    global _cached_df
    if _cached_df is None or force_reload:
        _cached_df = load_transactions()
    return _cached_df
