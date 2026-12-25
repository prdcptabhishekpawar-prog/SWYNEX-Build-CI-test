# SWYNEX DevOps Internship - Task 2: Build CI Tests

Automated CI **lint** and **test** gates for a simulated delivery pipeline using **synthetic practice data**.

## Project Files
- `.github/workflows/ci.yml` - GitHub Actions CI workflow (lint, validation, pytest, artifact upload).
- `data/practice-data.csv` & `data/data-dictionary.csv` - Official synthetic input data (24 rows: `RUN-0001` to `RUN-0024`).
- `scripts/validate_pipeline.py` - Python validator producing `output/validation_report.json`.
- `tests/test_pipeline.py` - Automated `pytest` tests for T01, T02, and T03.
- `output/validation_report.json` - Generated JSON validation output.
- `evidence/validation-template.csv` - T01-T03 expected, observed, status, and evidence table.
- `evidence/pytest-output.txt` & `evidence/flake8-output.txt` - Captured local test and lint logs.
- `requirements.txt` & `tests/requirements.txt` - Dependencies (`pytest`, `flake8`).

## Tools & Workflow
- **Tools:** Python (3.11+ in CI, 3.14 locally), `flake8` (Lint Gate), `pytest` (Test Gate), GitHub Actions.
- **Workflow:** `data/practice-data.csv` -> `scripts/validate_pipeline.py` -> `output/validation_report.json`.

## Run Locally

    python -m pip install -r requirements.txt
    python -m flake8 scripts tests
    python scripts/validate_pipeline.py data/practice-data.csv
    python -m pytest -v

## Validation Summary

| ID | Case | Expected | Observed | Result | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| T01 | Normal input | 24/24 valid, 0 errors | `valid=true`, 24/24 | PASS | `output/validation_report.json`, `evidence/pytest-output.txt` |
| T02 | Missing/empty input | Fails cleanly (`valid=false`) | Both returned `valid=false`, 0 rows | PASS | `evidence/pytest-output.txt` |
| T03 | Constraint violation | Catches invalid/duplicate rows | 4 errors caught, 1/2 valid | PASS | `evidence/pytest-output.txt` |

## Assumptions & Limitations
- All datasets are **synthetic/fictional** for internship practice; no passwords, API keys, or real records exist.
- `duration_seconds` must be a positive integer (`> 0`) and `run_id` values must be unique.
- Allowed `stage` and `status` values are based on the supplied practice CSV.
