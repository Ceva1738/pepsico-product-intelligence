
import os

import pytest
from sqlalchemy import text
from src.config import get_engine

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def engine():
    if os.getenv("RUN_DB_TESTS") != "1":
        pytest.skip("Set RUN_DB_TESTS=1 to run database integration tests.")
    db_engine = get_engine()
    yield db_engine
    db_engine.dispose()


def test_database_connection(engine):
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        assert result.scalar() == 1


def test_required_schemas(engine):
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT schema_name
            FROM information_schema.schemata
        """))

        schemas = set(result.scalars())

        assert {"raw", "staging", "analytics"}.issubset(
            schemas
        )


def test_raw_table_count(engine):
    with engine.connect() as conn:
        count = conn.execute(text("""
            SELECT COUNT(*)
            FROM raw.pepsico_products
        """)).scalar()

        assert count == 223


def test_staging_table_count(engine):
    with engine.connect() as conn:
        count = conn.execute(text("""
            SELECT COUNT(*)
            FROM staging.pepsico_products
        """)).scalar()

        assert count == 191


def test_analytics_views(engine):
    expected_views = {
        "portfolio_summary",
        "category_summary",
        "region_summary",
        "launch_trends",
        "ownership_summary",
        "product_details"
    }

    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT table_name
            FROM information_schema.views
            WHERE table_schema = 'analytics'
        """))

        assert expected_views.issubset(
            set(result.scalars())
        )

        for view in expected_views:
            conn.execute(text(
                f"SELECT * FROM analytics.{view} LIMIT 1"
            )).fetchone()


def test_portfolio_summary(engine):
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT *
            FROM analytics.portfolio_summary
        """)).mappings().one()

        assert result["total_records"] == 191
        assert result["unique_products"] == 187
        assert result["active_records"] == 154
        assert result["discontinued_records"] == 37
        assert result["total_categories"] == 23
        assert result["total_regions"] == 15

        assert float(
            result["discontinued_percentage"]
        ) == pytest.approx(19.37, abs=0.01)


def test_loaded_records_match_csv(engine):
    from collections import Counter
    from src.transform_data import COLUMNS, extract, transform
    raw = extract()
    clean = transform(raw)
    with engine.connect() as conn:
        for schema, frame in [("raw", raw), ("staging", clean)]:
            # Table and column identifiers are fixed, not user input.
            records = conn.execute(text(f"SELECT {', '.join(COLUMNS)} FROM {schema}.pepsico_products"))
            assert Counter(tuple(row) for row in records) == Counter(frame.itertuples(index=False, name=None))

def test_category_summary_normalized(engine):
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT category, total_records, discontinued_records FROM analytics.category_summary"
        )).fetchall()
    counts = {r[0]: (r[1], r[2]) for r in rows}
    assert len(counts) == 23
    assert counts["Fruit Juice"] == (5, 3)
    assert counts["Water"] == (10, 4)
    assert counts["Sports Drink"] == (11, 7)
    assert not {"Juices", "Fruit Juices", "Bottled Water"} & counts.keys()
