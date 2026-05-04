"""Dashboard metrics and series for APIs."""
from __future__ import annotations

import pandas as pd

from app.data_service import get_dataframe


def kpis(df: pd.DataFrame | None = None) -> dict:
    d = df if df is not None else get_dataframe()
    total_sales = float(d["total_price"].sum())
    order_count = int(d["order_id"].nunique())
    line_count = int(len(d))
    avg_order_value = float(total_sales / order_count) if order_count else 0.0
    unique_customers = int(d["customer_id"].nunique())
    return {
        "total_sales": round(total_sales, 2),
        "total_orders": order_count,
        "line_items": line_count,
        "average_order_value": round(avg_order_value, 2),
        "unique_customers": unique_customers,
    }


def sales_by_month(df: pd.DataFrame | None = None) -> dict:
    d = df if df is not None else get_dataframe()
    d = d.copy()
    d["period"] = d["order_date"].dt.to_period("M").astype(str)
    g = d.groupby("period", as_index=False)["total_price"].sum().sort_values("period")
    return {
        "labels": g["period"].tolist(),
        "values": [round(float(x), 2) for x in g["total_price"].tolist()],
    }


def sales_by_category(df: pd.DataFrame | None = None) -> dict:
    d = df if df is not None else get_dataframe()
    g = (
        d.groupby("product_category", as_index=False)["total_price"]
        .sum()
        .sort_values("total_price", ascending=False)
    )
    return {
        "labels": g["product_category"].tolist(),
        "values": [round(float(x), 2) for x in g["total_price"].tolist()],
    }


def top_products(limit: int = 10, df: pd.DataFrame | None = None) -> dict:
    d = df if df is not None else get_dataframe()
    g = (
        d.groupby("product_id", as_index=False)
        .agg(revenue=("total_price", "sum"), units=("quantity", "sum"))
        .sort_values("revenue", ascending=False)
        .head(limit)
    )
    return {
        "labels": [f"Product {pid}" for pid in g["product_id"].tolist()],
        "product_ids": g["product_id"].tolist(),
        "revenue": [round(float(x), 2) for x in g["revenue"].tolist()],
        "units": [int(x) for x in g["units"].tolist()],
    }


def orders_per_day(sample_max: int = 90, df: pd.DataFrame | None = None) -> dict:
    """Recent daily order counts for trend sparkline."""
    d = df if df is not None else get_dataframe()
    daily = (
        d.assign(day=d["order_date"].dt.date)
        .groupby("day", as_index=False)
        .agg(orders=("order_id", "nunique"), revenue=("total_price", "sum"))
        .sort_values("day")
    )
    if len(daily) > sample_max:
        daily = daily.tail(sample_max)
    return {
        "labels": [str(x) for x in daily["day"].tolist()],
        "orders": [int(x) for x in daily["orders"].tolist()],
        "revenue": [round(float(x), 2) for x in daily["revenue"].tolist()],
    }


def filter_by_date_range(
    start: pd.Timestamp, end: pd.Timestamp, df: pd.DataFrame | None = None
) -> pd.DataFrame:
    d = df if df is not None else get_dataframe()
    start = pd.Timestamp(start).normalize()
    end = pd.Timestamp(end).normalize() + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
    m = (d["order_date"] >= start) & (d["order_date"] <= end)
    return d.loc[m].copy()
