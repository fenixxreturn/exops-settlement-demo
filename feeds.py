"""External data-feed ingestion for market settlement.
Pluggable REST source (sports / government / market APIs), normalized to one shape so the
rest of the pipeline never cares where the data came from."""
import requests


def normalize(e: dict) -> dict:
    return {
        "event_id": str(e.get("id") or e.get("event_id") or ""),
        "status": (e.get("status") or "").lower(),      # scheduled | final | cancelled
        "winner": e.get("winner") or e.get("result"),
        "home": e.get("home"),
        "away": e.get("away"),
    }


def fetch_events(url: str, timeout: int = 15) -> list[dict]:
    """Pull raw events from an external feed and normalize. Raises on transport/HTTP error
    so the pipeline can fail closed rather than settle on partial data."""
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    events = data if isinstance(data, list) else data.get("events", [])
    return [normalize(e) for e in events]
