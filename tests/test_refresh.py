"""Write-path tests ONLY against a disposable test database."""
import os
import pandas as pd
import pytest
from sqlalchemy import text

from src.config import get_engine
from src.load_data import load_frames
from src.transform_data import extract, transform

pytestmark = [pytest.mark.integration, pytest.mark.mutation]


@pytest.fixture
def engine():
    if os.getenv("RUN_MUTATION_TESTS") != "1" or os.getenv("RUN_DB_TESTS") != "1":
        pytest.skip("Write tests require explicit opt-in and a disposable database.")
    engine = get_engine()
    # A naming guard prevents accidental refresh tests on the working data_analytics DB.
    if not engine.url.database.endswith("_test"):
        engine.dispose()
        pytest.fail("Write tests require a database name ending with _test.")
    yield engine
    engine.dispose()


def test_idempotent_refresh(engine):
    raw = extract()
    clean = transform(raw)
    for _ in range(2):
        assert load_frames(engine, raw, clean) == (223, 191)
    with engine.connect() as conn:
        assert conn.execute(text("SELECT COUNT(*) FROM analytics.product_details")).scalar_one() == 191


def test_failed_refresh_rolls_back(engine, monkeypatch):
    raw = extract()
    clean = transform(raw)
    load_frames(engine, raw, clean)
    original = pd.DataFrame.to_sql

    def fail_staging(self, *args, **kwargs):
        if kwargs.get("schema") == "staging":
            raise RuntimeError("Simulated staging write error")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(pd.DataFrame, "to_sql", fail_staging)
    with pytest.raises(RuntimeError, match="Simulated"):
        load_frames(engine, raw, clean)
    with engine.connect() as conn:
        assert conn.execute(text("SELECT COUNT(*) FROM raw.pepsico_products")).scalar_one() == 223
        assert conn.execute(text("SELECT COUNT(*) FROM staging.pepsico_products")).scalar_one() == 191
        assert conn.execute(text("SELECT COUNT(*) FROM analytics.product_details")).scalar_one() == 191


def test_powerbi_role_read_only(engine):
    from src.config import SQL_DIR
    # Test privileges transactionally; the role and grants are not persisted.
    with engine.connect() as conn:
        txn = conn.begin()
        try:
            conn.execute(text((SQL_DIR / "03_grant_powerbi_reader.sql").read_text()))
            assert conn.execute(text("SELECT has_schema_privilege('powerbi_reader', 'analytics', 'USAGE')")).scalar_one()
            assert conn.execute(text("SELECT has_table_privilege('powerbi_reader', 'analytics.product_details', 'SELECT')")).scalar_one()
            assert not conn.execute(text("SELECT has_table_privilege('powerbi_reader', 'staging.pepsico_products', 'SELECT')")).scalar_one()
            assert not conn.execute(text("SELECT has_table_privilege('powerbi_reader', 'staging.pepsico_products', 'INSERT')")).scalar_one()
            conn.execute(text("SET LOCAL ROLE powerbi_reader"))
            assert conn.execute(text("SELECT COUNT(*) FROM analytics.product_details")).scalar_one() == 191
        finally:
            txn.rollback()
