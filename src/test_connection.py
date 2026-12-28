"""Manual database connection check; no connections are opened on import."""

if __package__ in (None, ""):  # Direct script execution compatibility
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import text

from src.config import get_engine


def main():
    engine = get_engine()
    try:
        with engine.connect() as conn:
            print("Connected successfully:", conn.execute(text("SELECT current_database()")).scalar_one())
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
