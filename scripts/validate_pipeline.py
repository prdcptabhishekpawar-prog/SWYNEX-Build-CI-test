"""Validate synthetic delivery pipeline CSV data for CI checks."""

import csv
import json
from pathlib import Path
import sys

REQUIRED_COLUMNS = [
    "run_id",
    "stage",
    "status",
    "duration_seconds",
    "version",
]
ALLOWED_STAGES = {"received", "processing", "shipped", "complete"}
ALLOWED_STATUSES = {"pending", "open", "closed"}


def validate_csv(file_path):
    """Validate a pipeline CSV file and return a structured report."""
    path = Path(file_path)
    errors = []

    if not path.exists():
        return {
            "file": str(path),
            "valid": False,
            "total_rows": 0,
            "valid_rows": 0,
            "errors": [f"Input file not found: {path}"],
        }

    with path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        headers = reader.fieldnames or []

        if not headers:
            return {
                "file": str(path),
                "valid": False,
                "total_rows": 0,
                "valid_rows": 0,
                "errors": ["Input CSV file is empty or missing headers."],
            }

        missing_cols = [col for col in REQUIRED_COLUMNS if col not in headers]
        if missing_cols:
            msg = f"Missing required columns: {', '.join(missing_cols)}"
            return {
                "file": str(path),
                "valid": False,
                "total_rows": 0,
                "valid_rows": 0,
                "errors": [msg],
            }

        rows = list(reader)

    if not rows:
        return {
            "file": str(path),
            "valid": False,
            "total_rows": 0,
            "valid_rows": 0,
            "errors": ["Input CSV contains headers but no data rows."],
        }

    seen_run_ids = set()
    valid_rows = 0

    for idx, row in enumerate(rows, start=2):
        row_errors = []

        run_id = (row.get("run_id") or "").strip()
        stage = (row.get("stage") or "").strip()
        status = (row.get("status") or "").strip()
        duration_raw = (row.get("duration_seconds") or "").strip()
        version = (row.get("version") or "").strip()

        if not run_id:
            row_errors.append(f"Row {idx}: missing run_id.")
        elif run_id in seen_run_ids:
            row_errors.append(f"Row {idx}: duplicate run_id '{run_id}'.")
        else:
            seen_run_ids.add(run_id)

        if stage not in ALLOWED_STAGES:
            row_errors.append(f"Row {idx}: invalid stage '{stage}'.")

        if status not in ALLOWED_STATUSES:
            row_errors.append(f"Row {idx}: invalid status '{status}'.")

        try:
            duration = int(duration_raw)
            if duration <= 0:
                row_errors.append(
                    f"Row {idx}: duration_seconds must be > 0."
                )
        except ValueError:
            row_errors.append(
                f"Row {idx}: invalid duration_seconds '{duration_raw}'."
            )

        if not version:
            row_errors.append(f"Row {idx}: missing version.")

        if row_errors:
            errors.extend(row_errors)
        else:
            valid_rows += 1

    return {
        "file": str(path),
        "valid": len(errors) == 0,
        "total_rows": len(rows),
        "valid_rows": valid_rows,
        "errors": errors,
    }


def main():
    """Run validation on default practice data and save JSON report."""
    input_path = sys.argv[1] if len(sys.argv) > 1 else "data/practice-data.csv"
    output_path = Path("output/validation_report.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    report = validate_csv(input_path)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps(report, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
