"""
eCFR API - Electronic Code of Federal Regulations
https://www.ecfr.gov/api/versioner/v1
Never cache eCFR for more than 24 hours.
"""
import httpx
from datetime import datetime, timezone
from typing import Optional

ECFR_BASE = "https://www.ecfr.gov"


async def get_title24_last_amended() -> Optional[str]:
    """Get the latest_amended_on date for Title 24 (HUD regulations)."""
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            r = await client.get(f"{ECFR_BASE}/api/versioner/v1/titles")
            data = r.json()
            titles = data.get("titles", [])
            for title in titles:
                if str(title.get("number")) == "24":
                    amended = title.get("latest_amended_on") or title.get("latest_issue_date")
                    return amended
            return None
        except Exception:
            return None


async def search_ecfr(query: str, title: str = "24", limit: int = 5) -> list:
    """Search eCFR for relevant regulations."""
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            r = await client.get(
                f"{ECFR_BASE}/api/search/v1/results",
                params={"query": query, "title": title, "per_page": limit},
            )
            data = r.json()
            return data.get("results", [])[:limit]
        except Exception:
            return []
