"""Extract and validate a historical product snapshot without altering its source."""

if __package__ in (None, ""):  # Direct script execution compatibility
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import logging
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd

from src.config import RAW_PATH, PROCESSED_PATH

LOGGER = logging.getLogger(__name__)
COLUMNS = ["product_name", "year_launched", "status", "region_served", "category", "ownership"]
TEXT_COLUMNS = [c for c in COLUMNS if c != "year_launched"]
VALID_STATUSES = {"Active", "Discontinued"}
# Explicit synonym mapping; preserve unrelated product subcategories.
CATEGORY_MAP = {"Juices": "Fruit Juice", "Fruit Juices": "Fruit Juice",
                "Bottled Water": "Water"}

MIN_YEAR, MAX_YEAR = 1800, 2021  # Historical source snapshot, not a live feed.


def normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    result.columns = result.columns.str.strip().str.lower().str.replace(r"\s+", "_", regex=True)
    if len(result.columns) != len(COLUMNS) or set(result.columns) != set(COLUMNS):
        raise ValueError("Unexpected CSV schema; expected exactly the six catalog columns.")
    return result[COLUMNS]


def extract(path: Path = RAW_PATH) -> pd.DataFrame:
    # Keep literal strings such as 'NA' rather than silently converting to null.
    frame = normalize_columns(pd.read_csv(path, keep_default_na=False, encoding="utf-8-sig"))
    if frame.empty:
        raise ValueError("Source dataset is empty.")
    return frame


def transform(frame: pd.DataFrame) -> pd.DataFrame:
    clean = normalize_columns(frame)
    if clean.empty or clean.isna().any().any():
        raise ValueError("Empty dataset or missing values detected.")
    for col in TEXT_COLUMNS:
        clean[col] = clean[col].astype("string").str.strip()
        if clean[col].eq("").any():
            raise ValueError(f"Empty text fields detected: {col}.")
    if not clean["status"].isin(VALID_STATUSES).all():
        raise ValueError("Invalid product status detected.")
    years = pd.to_numeric(clean["year_launched"], errors="coerce")
    if not years.between(MIN_YEAR, MAX_YEAR).all() or not years.mod(1).eq(0).all():
        raise ValueError(f"Launch years must be whole numbers between {MIN_YEAR} and {MAX_YEAR}.")
    clean["year_launched"] = years.astype("int64")
    # Normalize known aliases only; the extract/raw table retains the source labels.
    clean["category"] = clean["category"].replace(CATEGORY_MAP)
    # Distinct normalized rows, not distinct names: retain multi-region entries.
    return clean.drop_duplicates().reset_index(drop=True)


def write_processed(frame: pd.DataFrame, path: Path = PROCESSED_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", suffix=".tmp",
                                dir=path.parent, delete=False) as handle:
            tmp = Path(handle.name)
            frame.to_csv(handle, index=False)
        os.replace(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def main() -> None:
    raw = extract()
    clean = transform(raw)
    write_processed(clean)
    print(f"Original records: {len(raw)}")
    print(f"Duplicates removed: {len(raw) - len(clean)}")
    print(f"Clean records: {len(clean)}")


if __name__ == "__main__":
    main()
