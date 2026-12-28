import logging

import pandas as pd

from src import run_pipeline as pipeline
from src.transform_data import COLUMNS


def test_csv_only_does_not_contact_database(monkeypatch):
    frame = pd.DataFrame([["Product", 2021, "Active", "Worldwide", "Snack", "PepsiCo"]], columns=COLUMNS)
    saved = []
    monkeypatch.setattr(pipeline, "extract", lambda: frame)
    monkeypatch.setattr(pipeline, "write_processed", lambda result: saved.append(result.copy()))
    def unexpected_connection():
        raise AssertionError("CSV-only mode cannot contact the database")
    monkeypatch.setattr(pipeline, "get_engine", unexpected_connection)
    assert pipeline.run_pipeline(csv_only=True) == 0
    assert len(saved) == 1


def test_failed_stage_logs_type_not_sensitive_exception(monkeypatch, caplog):
    def bad_extract():
        raise ValueError("private-value-test")
    monkeypatch.setattr(pipeline, "extract", bad_extract)
    with caplog.at_level(logging.INFO, logger="pipeline"):
        assert pipeline.run_pipeline(csv_only=True) == 1
    assert "stage=extract" in caplog.text
    assert "ValueError" in caplog.text
    assert "private-value-test" not in caplog.text
