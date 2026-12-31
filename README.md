# Lab Checkout Simulator & Audit Log Tool

![CI](https://github.com/manavi773/lab-checkout-audit/actions/workflows/ci.yml/badge.svg)

A lightweight Python state machine, CLI, and static web dashboard that simulates lab equipment scan events (`checkout`, `return`), enforces borrowing rules, flags conflicts, and exports structured audit logs.

Built for **SOSC Recruitment — Challenge 3 (Open Innovation)**.

## Problem

Campus labs often track shared hardware (multimeters, dev kits, probes) manually, which makes it easy to miss double checkouts, unknown asset IDs, or orphan returns. This tool simulates scan streams locally without needing RFID/QR hardware or a database, validates each transition against strict rules, and produces a readable audit trail.

## Features

- **State Machine Engine (`src/engine.py`)**: Tracks `available`, `checked_out`, and `flagged` states while catching conflicts such as:
  - `DOUBLE_CHECKOUT` — trying to check out an item that is already out
  - `UNKNOWN_ITEM` — scanning an ID not in the lab catalog
  - `ORPHAN_RETURN` — returning an item that isn't currently checked out
  - `BADGE_REJECTED`, `OVERDUE_FLAG`, `RETURNED_DAMAGED`, `ITEM_FLAGGED`
- **CSV & JSON Exporters (`src/exporters.py`)**: Generates `outputs/audit_log.csv` and `outputs/audit_report.json` with summary counts and final item states.
- **CLI Runner (`src/cli.py`)**: Processes `data/sample_scans.json` (or any custom scan JSON) in one command.
- **Static Web Dashboard (`web/index.html`)**: Displays summary cards (`Total Events`, `Accepted`, `Flagged`) and filterable audit logs.
- **Automated Tests & CI**: `pytest` unit tests in `tests/test_engine.py`, automated via `.github/workflows/ci.yml`.

## Tech Stack

- **Language:** Python 3.12+
- **Testing:** `pytest`
- **Frontend:** Vanilla HTML, CSS, JavaScript
- **CI / Hosting:** GitHub Actions, GitHub Pages

## Project Structure

```text
lab-checkout-audit/
├── .github/workflows/ci.yml   # GitHub Actions pytest workflow
├── data/sample_scans.json     # Simulated checkout/return scan events
├── outputs/                   # Generated CSV and JSON audit reports
├── src/
│   ├── engine.py              # Core state machine & conflict rules
│   ├── exporters.py           # CSV and JSON writers
│   └── cli.py                 # Command-line runner
├── tests/test_engine.py       # Unit tests for state transitions & flags
├── web/
│   ├── index.html             # Filterable static audit dashboard
│   └── audit_report.json      # Copy of outputs/audit_report.json for Pages
├── pyproject.toml             # pytest pythonpath configuration
└── requirements.txt           # Project dependencies
```

## How to Run

```powershell
# Run unit tests
pytest -v

# Run CLI on sample scans and export CSV/JSON
python -m src.cli
```

## Screenshots & Sample Output

![Lab Checkout Audit Dashboard](docs/dashboard.png)

Sample CLI summary (`outputs/audit_report.json`):

```json
{
  "total_events": 5,
  "accepted": 2,
  "flagged": 3
}
```

## Live Dashboard

[https://manavi773.github.io/lab-checkout-audit/web/](https://manavi773.github.io/lab-checkout-audit/web/)