# E-Commerce Sales Insights

Web dashboard for a simulated e-commerce business: KPIs, interactive charts (Chart.js), and date-range reports as **PDF** or **CSV**. Backend is **Flask** + **pandas**; data is a synthetic CSV (1,000+ rows) you generate locally.

## Prerequisites

- Python 3.10+
- pip

## Quick start

```bash
cd ecommerce-sales-insights
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/generate_dataset.py
python run.py
```

Open **http://127.0.0.1:5000** for the dashboard and use **Reports** in the nav for exports.

## Project layout

| Path | Role |
|------|------|
| `scripts/generate_dataset.py` | Builds `data/transactions.csv` (synthetic + noisy fields for cleaning). |
| `app/data_service.py` | Loads CSV, normalizes dates/categories, fixes bad line totals. |
| `app/analytics.py` | KPIs and series used by the API. |
| `app/reports.py` | PDF (fpdf2) and CSV report builders for a date range. |
| `app/routes.py` | Pages and `/api/*` endpoints. |
| `templates/`, `static/` | HTML, CSS, JS (Chart.js from CDN). |

## API (for integration or coursework)

- `GET /api/kpis` — total sales, orders, AOV, unique customers, line count  
- `GET /api/sales_by_month` — monthly revenue series  
- `GET /api/sales_by_category` — category totals  
- `GET /api/top_products?limit=10` — top products by revenue  
- `GET /api/orders_per_day` — recent daily orders and revenue  
- `GET /api/meta` — row count and dataset date span  
- `GET /api/generate_report?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD&format=pdf|csv` — file download  

## Course documentation

Use your institution’s report template (Abstract, Introduction, Methods, Results, Conclusions). Point **Methods** to this README and to the cleaning logic in `data_service.py`; **Results** can include screenshots of the dashboard and a sample PDF/CSV.

## License

Educational use. Dataset and code are synthetic examples for learning.
