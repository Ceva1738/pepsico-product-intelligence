import pandas as pd
import pytest

from src.transform_data import COLUMNS, transform, write_processed


@pytest.fixture
def example():
    return pd.DataFrame([[" Sample ", 2020, "Active", "Worldwide", "Snack", "PepsiCo"]], columns=COLUMNS)


def test_trimming_and_deduplication(example):
    duplicate = example.copy()
    duplicate["product_name"] = "Sample"
    result = transform(pd.concat([example, duplicate], ignore_index=True))
    assert len(result) == 1
    assert result.loc[0, "product_name"] == "Sample"


def test_retains_product_across_regions(example):
    other = example.copy()
    other["region_served"] = "Mexico"
    assert len(transform(pd.concat([example, other], ignore_index=True))) == 2


@pytest.mark.parametrize("column,value", [
    ("product_name", ""), ("category", None), ("status", "Unknown"),
    ("year_launched", 2020.5), ("year_launched", 2022),
    ("year_launched", 1799), ("year_launched", "invalid"), ("ownership", "  "),
])
def test_invalid_data_rejected(example, column, value):
    example[column] = value
    with pytest.raises(ValueError):
        transform(example)


def test_missing_column_rejected(example):
    with pytest.raises(ValueError):
        transform(example.drop(columns=["status"]))


def test_extra_column_rejected(example):
    with pytest.raises(ValueError):
        transform(example.assign(extra="unexpected"))


def test_empty_dataset_rejected(example):
    with pytest.raises(ValueError):
        transform(example.iloc[0:0])


def test_processed_file_atomic_replacement(example, tmp_path):
    path = tmp_path / "processed.csv"
    write_processed(transform(example), path)
    assert pd.read_csv(path).loc[0, "product_name"] == "Sample"
    assert sorted(x.name for x in tmp_path.iterdir()) == ["processed.csv"]
