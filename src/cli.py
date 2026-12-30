from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.engine import process_scans
from src.exporters import write_audit_csv, write_audit_json

DEFAULT_CATALOG = {
    "LAB-101": {"name": "Digital Multimeter"},
    "LAB-102": {"name": "ESP32 Kit"},
    "LAB-103": {"name": "Oscilloscope Probe Set"},
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run lab checkout audit simulation.")
    parser.add_argument(
        "--scans",
        type=Path,
        default=Path("data/sample_scans.json"),
        help="Path to scan events JSON file",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("outputs"),
        help="Directory for exported CSV and JSON reports",
    )
    parser.add_argument(
        "--max-days",
        type=int,
        default=7,
        help="Maximum allowed checkout days before flagging overdue returns",
    )
    args = parser.parse_args()

    scans = json.loads(args.scans.read_text(encoding="utf-8"))
    state, audit_log = process_scans(DEFAULT_CATALOG, scans, max_days=args.max_days)

    write_audit_csv(args.out_dir / "audit_log.csv", audit_log)
    write_audit_json(args.out_dir / "audit_report.json", state, audit_log)

    flagged = sum(1 for e in audit_log if e.status == "FLAGGED")
    print(f"Processed {len(audit_log)} scans ({flagged} flagged). Reports saved to {args.out_dir}")


if __name__ == "__main__":
    main()