"""Automated CI tests for SWYNEX Task 2 delivery pipeline validation."""

from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.validate_pipeline import validate_csv  # noqa: E402


def test_t01_normal_input():
    """T01: Official synthetic practice-data.csv passes validation."""
    report = validate_csv(ROOT_DIR / "data" / "practice-data.csv")
    assert report["valid"] is True
    assert report["total_rows"] == 24
    assert report["valid_rows"] == 24
    assert report["errors"] == []


def test_t02_missing_file(tmp_path):
    """T02a: Missing input file fails validation cleanly."""
    missing = tmp_path / "does-not-exist.csv"
    report = validate_csv(missing)
    assert report["valid"] is False
    assert report["total_rows"] == 0
    assert any("not found" in err.lower() for err in report["errors"])


def test_t02_empty_csv(tmp_path):
    """T02b: Empty CSV file fails validation cleanly."""
    empty_file = tmp_path / "empty.csv"
    empty_file.write_text("", encoding="utf-8")
    report = validate_csv(empty_file)
    assert report["valid"] is False
    assert report["total_rows"] == 0
    assert any("empty" in err.lower() for err in report["errors"])


def test_t03_constraint_violation(tmp_path):
    """T03: Invalid stage, status, duration, and duplicate ID are caught."""
    bad_csv = tmp_path / "invalid_synthetic.csv"
    bad_csv.write_text(
        "run_id,stage,status,duration_seconds,version\n"
        "RUN-9001,processing,pending,30,Version 1\n"
        "RUN-9001,bad_stage,broken,-10,Version 2\n",
        encoding="utf-8",
    )
    report = validate_csv(bad_csv)
    assert report["valid"] is False
    assert report["total_rows"] == 2
    assert report["valid_rows"] == 1
    combined = " ".join(report["errors"]).lower()
    assert "duplicate run_id" in combined
    assert "invalid stage" in combined
    assert "invalid status" in combined
    assert "duration_seconds must be > 0" in combined
