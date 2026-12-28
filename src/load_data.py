"""Idempotent, transaction-protected refresh of raw, staging and BI views."""

if __package__ in (None, ""):  # Direct script execution compatibility
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import logging

import pandas as pd
from sqlalchemy import text

from src.config import SQL_DIR, get_engine
from src.transform_data import COLUMNS, extract, transform, write_processed

LOGGER = logging.getLogger(__name__)
# Fixed project-local lock serializes cooperating refresh processes in a database.
LOCK_KEY = 19630421

VIEWS = ("portfolio_summary", "category_summary", "region_summary",
         "launch_trends", "ownership_summary", "product_details")


def initialize(conn):
    # Both SQL files are trusted, checked-in static migration scripts.
    conn.exec_driver_sql((SQL_DIR / "01_create_schemas.sql").read_text(encoding="utf-8"))
    conn.exec_driver_sql((SQL_DIR / "02_create_analytics_views.sql").read_text(encoding="utf-8"))


def validate_loaded(conn, raw: pd.DataFrame, clean: pd.DataFrame):
    raw_count = conn.execute(text("SELECT COUNT(*) FROM raw.pepsico_products")).scalar_one()
    clean_count = conn.execute(text("SELECT COUNT(*) FROM staging.pepsico_products")).scalar_one()
    if (raw_count, clean_count) != (len(raw), len(clean)):
        raise ValueError("Database record counts do not match the source/transformed data.")
    detail_count = conn.execute(text("SELECT COUNT(*) FROM analytics.product_details")).scalar_one()
    summary = conn.execute(text("SELECT * FROM analytics.portfolio_summary")).mappings().one()
    active = int(clean["status"].eq("Active").sum())
    discontinued = int(clean["status"].eq("Discontinued").sum())
    if detail_count != len(clean) or summary["total_records"] != len(clean):
        raise ValueError("Analytics record count mismatch.")
    if (summary["active_records"], summary["discontinued_records"]) != (active, discontinued):
        raise ValueError("Analytics status counts do not match transformed records.")
    if (summary["unique_products"], summary["total_categories"], summary["total_regions"]) != (
        clean["product_name"].str.lower().nunique(), clean["category"].nunique(), clean["region_served"].nunique()
    ):
        raise ValueError("Analytics distinct counts do not match transformed records.")
    return raw_count, clean_count


def load_frames(engine, raw: pd.DataFrame, clean: pd.DataFrame) -> tuple[int, int]:
    # The caller supplies transformed data; reject mismatches before writing.
    expected = transform(raw)
    pd.testing.assert_frame_equal(expected, clean.reset_index(drop=True))
    # Preserve rows and text in the raw table; standardize only column names/types.
    raw = raw[COLUMNS].copy()
    raw["year_launched"] = pd.to_numeric(raw["year_launched"]).astype("int64")
    with engine.begin() as conn:
        conn.execute(text("SELECT pg_advisory_xact_lock(:lock_key)"), {"lock_key": LOCK_KEY})
        initialize(conn)
        # Plain TRUNCATE (no CASCADE) and inserts share one transaction. On error,
        # PostgreSQL rolls back the refresh; existing view definitions remain valid.
        conn.execute(text("TRUNCATE TABLE raw.pepsico_products, staging.pepsico_products"))
        for schema, frame in [("raw", raw), ("staging", clean)]:
            frame.to_sql("pepsico_products", conn, schema=schema, if_exists="append",
                         index=False, chunksize=500, method="multi")
        return validate_loaded(conn, raw, clean)


def main():
    raw = extract()
    clean = transform(raw)
    engine = get_engine()
    try:
        raw_count, clean_count = load_frames(engine, raw, clean)
    finally:
        engine.dispose()
    write_processed(clean)
    print(f"Database validation successful: {raw_count} raw, {clean_count} clean.")


if __name__ == "__main__":
    main()
