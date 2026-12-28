"""Print a compact profile of the supplied historical CSV."""

if __package__ in (None, ""):  # Direct script execution compatibility
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import logging

from src.transform_data import extract

LOGGER = logging.getLogger(__name__)


def main() -> None:
    df = extract()
    print(df.head().to_string(index=False))
    print(f"Rows: {len(df)} | Columns: {len(df.columns)}")
    print("Data types:\n", df.dtypes)
    print("Missing values:\n", df.isna().sum())
    print(f"Duplicate rows: {df.duplicated().sum()}")
    print("Distinct values:\n", df.nunique())
    print(df.describe(include="all"))


if __name__ == "__main__":
    main()
