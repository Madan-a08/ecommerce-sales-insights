"""Application configuration."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
TRANSACTIONS_CSV = DATA_DIR / "transactions.csv"

