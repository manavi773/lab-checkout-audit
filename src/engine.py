from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class AuditEvent:
    timestamp: str
    item_id: str
    user_id: str
    action: str
    status: str  # "ACCEPTED" or "FLAGGED"
    reason: str
    state_after: str


def process_scans(
    catalog: dict[str, dict[str, Any]],
    scans: list[dict[str, Any]],
    max_days: int = 7,
) -> tuple[dict[str, dict[str, Any]], list[AuditEvent]]:
    """Process scan events deterministically without mutating caller inputs."""
    state: dict[str, dict[str, Any]] = {
        item_id: {
            "name": info.get("name", item_id),
            "status": "available",
            "borrower": None,
            "days_out": 0,
        }
        for item_id, info in catalog.items()
    }
    audit_log: list[AuditEvent] = []

    for scan in scans:
        ts = str(scan.get("timestamp", ""))
        item_id = str(scan.get("item_id", ""))
        user_id = str(scan.get("user_id", ""))
        action = str(scan.get("action", "")).lower()
        badge_valid = bool(scan.get("badge_valid", True))
        days_out = int(scan.get("days_out", 0) or 0)
        damaged = bool(scan.get("damaged", False))

        if item_id not in state:
            audit_log.append(
                AuditEvent(ts, item_id, user_id, action, "FLAGGED", "UNKNOWN_ITEM", "missing")
            )
            continue

        item = state[item_id]

        if not badge_valid:
            audit_log.append(
                AuditEvent(ts, item_id, user_id, action, "FLAGGED", "BADGE_REJECTED", item["status"])
            )
            continue

        if action == "checkout":
            if item["status"] == "checked_out":
                audit_log.append(
                    AuditEvent(ts, item_id, user_id, action, "FLAGGED", "DOUBLE_CHECKOUT", item["status"])
                )
            elif item["status"] == "flagged":
                audit_log.append(
                    AuditEvent(ts, item_id, user_id, action, "FLAGGED", "ITEM_FLAGGED", item["status"])
                )
            else:
                item["status"] = "checked_out"
                item["borrower"] = user_id
                item["days_out"] = days_out
                audit_log.append(
                    AuditEvent(ts, item_id, user_id, action, "ACCEPTED", "OK", item["status"])
                )

        elif action == "return":
            if item["status"] != "checked_out":
                audit_log.append(
                    AuditEvent(ts, item_id, user_id, action, "FLAGGED", "ORPHAN_RETURN", item["status"])
                )
            else:
                reason = "OK"
                if damaged:
                    item["status"] = "flagged"
                    reason = "RETURNED_DAMAGED"
                elif days_out > max_days:
                    item["status"] = "flagged"
                    reason = "OVERDUE_FLAG"
                else:
                    item["status"] = "available"
                item["borrower"] = None
                item["days_out"] = 0
                audit_log.append(
                    AuditEvent(ts, item_id, user_id, action, "ACCEPTED", reason, item["status"])
                )

        else:
            audit_log.append(
                AuditEvent(ts, item_id, user_id, action, "FLAGGED", "UNKNOWN_ACTION", item["status"])
            )

    return state, audit_log