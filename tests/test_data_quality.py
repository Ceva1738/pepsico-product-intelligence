
from pathlib import Path

import pandas as pd
import pytest


BASE_DIR = Path(__file__).resolve().parents[1]

RAW_PATH = BASE_DIR / "data/raw/pepsico_products.csv"

CLEAN_PATH = (
    BASE_DIR / "data/processed/pepsico_products_clean.csv"
)


@pytest.fixture(scope="module")
def raw_df():
    return pd.read_csv(RAW_PATH)


@pytest.fixture(scope="module")
def clean_df():
    return pd.read_csv(CLEAN_PATH)


def test_raw_record_count(raw_df):
    assert len(raw_df) == 223


def test_clean_record_count(clean_df):
    assert len(clean_df) == 191


def test_duplicates_removed(raw_df, clean_df):
    assert len(raw_df) - len(clean_df) == 32


def test_no_duplicate_records(clean_df):
    assert clean_df.duplicated().sum() == 0


def test_no_missing_values(clean_df):
    assert clean_df.isnull().sum().sum() == 0


def test_valid_product_status(clean_df):
    valid_statuses = {"Active", "Discontinued"}

    assert set(clean_df["status"]).issubset(valid_statuses)


def test_valid_launch_years(clean_df):
    assert clean_df["year_launched"].between(
        1800, 2021
    ).all()


def test_required_columns(clean_df):
    required_columns = {
        "product_name",
        "year_launched",
        "status",
        "region_served",
        "category",
        "ownership"
    }

    assert required_columns.issubset(clean_df.columns)


def test_no_empty_text_fields(clean_df):
    text_columns = clean_df.select_dtypes(
        include=["object", "string"]
    )

    for column in text_columns.columns:
        assert text_columns[column].str.strip().ne("").all()


def test_processed_reproduces_source(raw_df, clean_df):
    from src.transform_data import transform
    expected = transform(raw_df)
    pd.testing.assert_frame_equal(expected, clean_df, check_dtype=False)


def test_case_insensitive_product_name_count(clean_df):
    # Match the report's case-insensitive DISTINCTCOUNT while preserving all records.
    assert clean_df["product_name"].str.lower().nunique() == 187

def test_normalized_category_counts(raw_df, clean_df):
    from src.transform_data import normalize_columns
    assert normalize_columns(raw_df)["category"].nunique() == 26
    assert clean_df["category"].nunique() == 23
    counts = clean_df["category"].value_counts()
    assert counts["Fruit Juice"] == 5
    assert counts["Water"] == 10
    assert not {"Juices", "Fruit Juices", "Bottled Water"} & set(counts.index)
    assert counts["Sports Drink"] == 11
    assert counts["Snack"] == 89
