"""
One-time script to generate a reference list of official zoning code URLs
for US cities with populations over 100,000.

Usage:
    cd backend
    python scripts/generate_city_urls.py

Output:
    backend/data/city_zoning_urls.json

The output file is used by jurisdiction_data.py to attempt live fetches
for custom cities, turning Tier 2 (training-only) extractions into
document-backed extractions where possible.

NOTE: URLs are Claude's best-effort from training data and have NOT been
verified by visiting each site. Run with --verify to attempt HTTP HEAD
checks on each URL before saving.
"""

import argparse
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

import anthropic
import httpx

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

OUTPUT_PATH = Path(__file__).parent.parent / "data" / "city_zoning_urls.json"

GENERATION_PROMPT = """You are a municipal zoning code research assistant with deep knowledge of US local government websites.

Generate a comprehensive JSON object mapping US city names to their official zoning code URLs.
Cover all US cities with a population over 100,000 — approximately 330 cities.

Use the city name format "City, ST" (e.g., "Austin, TX", "Seattle, WA", "Washington, DC").

For each city, provide:
- "url": The most direct URL to the city's official zoning/land use code. Prefer:
  1. Official city government domain (e.g., seattle.gov, austintexas.gov)
  2. Official hosted code platforms (municode.com, amlegal.com, codelibrary.amlegal.com, sterlingcodifiers.com)
  Over generic planning department home pages.
- "zone_hint": The most common multifamily/mixed-use residential zone abbreviation for this city (e.g., "RM-2", "MF-1", "R-3"). Use null if uncertain.
- "platform": One of "city_site", "municode", "amlegal", "sterling", "other" — indicates where the code is hosted.

Return ONLY valid JSON in this exact format (no explanation, no markdown):
{
  "Austin, TX": {
    "url": "https://...",
    "zone_hint": "MF-4",
    "platform": "municode"
  },
  "Seattle, WA": {
    "url": "https://...",
    "zone_hint": "MF1",
    "platform": "city_site"
  },
  ...all ~330 cities...
}

Include all 50 states. Prioritize accuracy of the URL domain — it is better to link to the planning department home page than to provide a broken deep link.
Do NOT include the 10 cities already in our pre-seeded list: DC, Chicago, Denver, NYC, LA, Houston, Phoenix, Philadelphia, San Antonio, Dallas.
"""


def generate_urls(client: anthropic.Anthropic) -> dict:
    logger.info("Calling Claude to generate city URL list (~330 cities)...")
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8192,
        messages=[{"role": "user", "content": GENERATION_PROMPT}],
    )
    raw = message.content[0].text.strip()

    # Strip markdown code fences if present
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    return json.loads(raw)


def verify_urls(cities: dict) -> dict:
    """Attempt HTTP HEAD on each URL and mark verified/failed."""
    logger.info("Verifying %d URLs (this may take a few minutes)...", len(cities))
    results = {}
    for city, data in cities.items():
        url = data.get("url")
        if not url:
            results[city] = {**data, "verified": False, "verify_status": "no_url"}
            continue
        try:
            resp = httpx.head(url, timeout=6, follow_redirects=True,
                              headers={"User-Agent": "Mozilla/5.0 (compatible; ZoningFeasibilityBot/1.0)"})
            ok = resp.status_code < 400
            results[city] = {**data, "verified": ok, "verify_status": str(resp.status_code)}
            status = "OK" if ok else f"HTTP {resp.status_code}"
            logger.info("  %-35s %s", city, status)
        except Exception as e:
            results[city] = {**data, "verified": False, "verify_status": f"error: {e}"}
            logger.warning("  %-35s FAILED: %s", city, e)
    return results


def main():
    parser = argparse.ArgumentParser(description="Generate city zoning URL reference list")
    parser.add_argument("--verify", action="store_true",
                        help="HTTP HEAD-check each URL after generation (slower but validates links)")
    parser.add_argument("--api-key", help="Anthropic API key (defaults to ANTHROPIC_API_KEY env var)")
    args = parser.parse_args()

    import os
    api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        logger.error("ANTHROPIC_API_KEY not set. Pass --api-key or set the environment variable.")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    try:
        cities = generate_urls(client)
        logger.info("Generated %d city entries.", len(cities))
    except json.JSONDecodeError as e:
        logger.error("Failed to parse Claude response as JSON: %s", e)
        sys.exit(1)

    if args.verify:
        cities = verify_urls(cities)
        verified = sum(1 for v in cities.values() if v.get("verified"))
        logger.info("Verification complete: %d/%d URLs responded OK.", verified, len(cities))

    output = {
        "_meta": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "model": "claude-sonnet-4-6",
            "total_cities": len(cities),
            "verified": args.verify,
            "note": (
                "URLs generated from Claude training data. "
                "Run with --verify to HTTP-check each link. "
                "Manual spot-checks recommended before production use."
            ),
        },
        "cities": cities,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    logger.info("Saved to %s", OUTPUT_PATH)

    if not args.verify:
        logger.info("Tip: run with --verify to HTTP HEAD-check all URLs.")


if __name__ == "__main__":
    main()
