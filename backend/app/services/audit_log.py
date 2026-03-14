"""
Audit Log — append-only log of every report generated.
Required for federal governance: records all data sources, versions, timestamps.
"""
import json
import aiofiles
import os
from datetime import datetime, timezone
from typing import Any, Dict

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "audit_logs")
LOG_FILE = os.path.join(LOG_DIR, "feasibility_audit.jsonl")


async def log_report(report_data: Dict[str, Any]) -> None:
    """Append a report to the audit log."""
    os.makedirs(LOG_DIR, exist_ok=True)
    entry = {
        "logged_at": datetime.now(timezone.utc).isoformat(),
        "address": report_data.get("address"),
        "project_type": report_data.get("project_type"),
        "overall_status": report_data.get("overall_status"),
        "sources": report_data.get("sources", []),
        "conflicts": [
            {"type": c.get("conflict_type"), "severity": c.get("severity")}
            for c in report_data.get("conflicts", [])
        ],
        "human_review": report_data.get("human_review_recommended", False),
        "ecfr_last_amended": report_data.get("ecfr_last_amended"),
        "report_generated_at": report_data.get("report_generated_at"),
    }
    async with aiofiles.open(LOG_FILE, "a", encoding="utf-8") as f:
        await f.write(json.dumps(entry) + "\n")
