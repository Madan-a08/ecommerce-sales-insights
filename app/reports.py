"""PDF and CSV report generation for a date range."""
from __future__ import annotations

import io
from datetime import datetime

import pandas as pd
from fpdf import FPDF

from app import analytics
class _ReportPDF(FPDF):
    def header(self) -> None:
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "E-Commerce Sales Insights - Summary Report", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


def build_csv(start, end) -> tuple[bytes, str]:
    df = analytics.filter_by_date_range(start, end)
    buf = io.StringIO()
    summary = df.groupby("order_id", as_index=False).agg(
        customer_id=("customer_id", "first"),
        order_date=("order_date", "first"),
        lines=("product_id", "count"),
        quantity=("quantity", "sum"),
        order_total=("total_price", "sum"),
    )
    summary.to_csv(buf, index=False)
    raw = buf.getvalue().encode("utf-8")
    fname = f"sales_report_{start.date()}_{end.date()}.csv"
    return raw, fname


def build_pdf(start, end) -> tuple[bytes, str]:
    df = analytics.filter_by_date_range(start, end)
    k = analytics.kpis(df)
    by_cat = analytics.sales_by_category(df)
    top = analytics.top_products(5, df)

    pdf = _ReportPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(
        0,
        7,
        f"Period: {start.date()} to {end.date()}\n"
        f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}\n",
    )
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Key metrics", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    rows = [
        ("Total sales", f"${k['total_sales']:,.2f}"),
        ("Total orders", str(k["total_orders"])),
        ("Average order value", f"${k['average_order_value']:,.2f}"),
        ("Unique customers", str(k["unique_customers"])),
        ("Line items in period", str(k["line_items"])),
    ]
    for label, val in rows:
        pdf.cell(80, 7, label + ":", border=0)
        pdf.cell(0, 7, val, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(6)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Sales by category", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    for lab, val in zip(by_cat["labels"], by_cat["values"], strict=False):
        pdf.cell(100, 6, str(lab), border=0)
        pdf.cell(0, 6, f"${val:,.2f}", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Top products (by revenue)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    for i, (pid, rev, u) in enumerate(
        zip(top["product_ids"], top["revenue"], top["units"], strict=False), start=1
    ):
        pdf.cell(
            0,
            6,
            f"{i}. {pid} - ${rev:,.2f} ({u} units)",
            new_x="LMARGIN",
            new_y="NEXT",
        )

    raw = pdf.output(dest="S")
    if isinstance(raw, str):
        raw = raw.encode("latin-1")
    fname = f"sales_report_{start.date()}_{end.date()}.pdf"
    return raw, fname
