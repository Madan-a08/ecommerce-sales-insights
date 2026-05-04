"""HTTP routes and JSON APIs."""
from __future__ import annotations

import io
from datetime import datetime

import pandas as pd
from flask import Blueprint, jsonify, render_template, request, send_file

from app import analytics
from app.data_service import get_dataframe
from app.reports import build_csv, build_pdf

bp = Blueprint("main", __name__)


def _parse_date(name: str) -> pd.Timestamp:
    raw = request.args.get(name) or request.form.get(name)
    if not raw:
        raise ValueError(f"Missing parameter: {name}")
    return pd.Timestamp(raw)


@bp.route("/")
def dashboard():
    return render_template("dashboard.html")


@bp.route("/reports")
def reports_page():
    return render_template("reports.html")


@bp.route("/health")
def health():
    return jsonify({"status": "ok", "time": datetime.utcnow().isoformat() + "Z"})


@bp.route("/api/kpis")
def api_kpis():
    return jsonify(analytics.kpis())


@bp.route("/api/sales_by_month")
def api_sales_by_month():
    return jsonify(analytics.sales_by_month())


@bp.route("/api/sales_by_category")
def api_sales_by_category():
    return jsonify(analytics.sales_by_category())


@bp.route("/api/top_products")
def api_top_products():
    limit = request.args.get("limit", default="10", type=int)
    limit = max(1, min(limit, 50))
    return jsonify(analytics.top_products(limit))


@bp.route("/api/orders_per_day")
def api_orders_per_day():
    return jsonify(analytics.orders_per_day())


@bp.route("/api/meta")
def api_meta():
    df = get_dataframe()
    return jsonify(
        {
            "rows": int(len(df)),
            "date_min": str(df["order_date"].min().date()),
            "date_max": str(df["order_date"].max().date()),
        }
    )


@bp.route("/api/generate_report", methods=["GET", "POST"])
def api_generate_report():
    try:
        if request.method == "POST":
            payload = request.get_json(silent=True) or {}
            start = pd.Timestamp(payload.get("start_date"))
            end = pd.Timestamp(payload.get("end_date"))
            fmt = (payload.get("format") or "pdf").lower()
        else:
            start = _parse_date("start_date")
            end = _parse_date("end_date")
            fmt = (request.args.get("format") or "pdf").lower()
    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400

    if pd.isna(start) or pd.isna(end):
        return jsonify({"error": "Invalid start_date or end_date"}), 400
    if end < start:
        return jsonify({"error": "end_date must be on or after start_date"}), 400

    try:
        if fmt == "csv":
            data, filename = build_csv(start, end)
            return send_file(
                io.BytesIO(data),
                as_attachment=True,
                download_name=filename,
                mimetype="text/csv",
            )
        if fmt == "pdf":
            data, filename = build_pdf(start, end)
            return send_file(
                io.BytesIO(data),
                as_attachment=True,
                download_name=filename,
                mimetype="application/pdf",
            )
        return jsonify({"error": "format must be pdf or csv"}), 400
    except Exception as exc:  # noqa: BLE001
        return jsonify({"error": str(exc)}), 500
