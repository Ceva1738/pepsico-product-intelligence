"""One-command full refresh with persistent, credential-safe logging."""

if __package__ in (None, ""):  # Direct script execution compatibility
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import argparse
import logging
import sys
import time
from logging.handlers import RotatingFileHandler

from src.config import LOG_DIR, get_engine
from src.load_data import load_frames
from src.transform_data import extract, transform, write_processed

LOGGER = logging.getLogger("pipeline")


def configure_logging():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler = RotatingFileHandler(LOG_DIR / "pipeline.log", maxBytes=1_000_000,
                                       backupCount=3, encoding="utf-8")
    console_handler = logging.StreamHandler(sys.stdout)
    for handler in (console_handler, file_handler):
        handler.setFormatter(formatter)
    logging.basicConfig(level=logging.INFO, handlers=[console_handler, file_handler], force=True)


def run_pipeline(*, csv_only: bool = False) -> int:
    start = time.perf_counter()
    stage = "extract"
    engine = None
    try:
        LOGGER.info("Starting product catalog pipeline%s", " (CSV only)" if csv_only else "")
        raw = extract()
        LOGGER.info("EXTRACT | rows=%d columns=%d", len(raw), len(raw.columns))
        stage = "transform"
        clean = transform(raw)
        LOGGER.info("TRANSFORM | clean=%d duplicates_removed=%d", len(clean), len(raw) - len(clean))
        if not csv_only:
            stage = "initialize/load/validate"
            engine = get_engine()
            raw_count, clean_count = load_frames(engine, raw, clean)
            LOGGER.info("LOAD | raw=%d staging=%d analytics validated", raw_count, clean_count)
        stage = "write processed CSV"
        write_processed(clean)
        LOGGER.info("SUCCESS | duration=%.2fs", time.perf_counter() - start)
        return 0
    except Exception as exc:
        # Avoid leaking URLs, secrets, SQL parameters, raw values or traceback in logs.
        LOGGER.error("FAILED | stage=%s | error_type=%s | duration=%.2fs",
                     stage, type(exc).__name__, time.perf_counter() - start)
        if stage == "initialize/load/validate":
            LOGGER.error("Check PostgreSQL connection, permissions and database schema. "
                         "Any uncommitted refresh changes were rolled back.")
        elif stage == "write processed CSV":
            LOGGER.error("Check file permissions/disk space; database may already be refreshed.")
        else:
            LOGGER.error("Check the CSV path, column names, required values, status and launch years.")
        return 1
    finally:
        if engine is not None:
            engine.dispose()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv-only", action="store_true", help="Validate and regenerate CSV without PostgreSQL.")
    args = parser.parse_args()
    configure_logging()
    raise SystemExit(run_pipeline(csv_only=args.csv_only))


if __name__ == "__main__":
    main()
