from __future__ import annotations

import csv
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from src.engine import AuditEvent


def write_audit_csv(path: Path, audit_log: list[AuditEvent]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "timestamp",
        "item_id",
        "user_id",
        "action",
        "status",
        "reason",
        "state_after",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for event in audit_log:
            writer.writerow(asdict(event))


def write_audit_json(
    path: Path,
    state: dict[str, dict[str, Any]],
    audit_log: list[AuditEvent],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    flagged_count = sum(1 for e in audit_log if e.status == "FLAGGED")
    payload = {
        "summary": {
            "total_events": len(audit_log),
            "accepted": len(audit_log) - flagged_count,
            "flagged": flagged_count,
        },
        "items": state,
        "audit_log": [asdict(e) for e in audit_log],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")