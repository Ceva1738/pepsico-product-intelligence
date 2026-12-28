"""Paths and credential-safe database configuration."""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = BASE_DIR / "data/raw/pepsico_products.csv"
PROCESSED_PATH = BASE_DIR / "data/processed/pepsico_products_clean.csv"
SQL_DIR = BASE_DIR / "sql"
LOG_DIR = BASE_DIR / "logs"


def database_url() -> URL:
    # Existing shell variables have priority over the local .env file.
    load_dotenv(BASE_DIR / ".env", override=False)
    required = ("DB_USER", "DB_PASSWORD", "DB_NAME")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise ValueError("Configure these variables in .env: " + ", ".join(missing))
    try:
        port = int(os.getenv("DB_PORT", "5432"))
    except ValueError:
        raise ValueError("DB_PORT must be an integer.") from None
    if not 1 <= port <= 65535:
        raise ValueError("DB_PORT must be between 1 and 65535.")
    return URL.create(
        "postgresql+psycopg2", username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"), host=os.getenv("DB_HOST", "localhost"),
        port=port, database=os.getenv("DB_NAME"),
    )


def get_engine():
    return create_engine(database_url(), pool_pre_ping=True, hide_parameters=True,
                         connect_args={"connect_timeout": 10})
