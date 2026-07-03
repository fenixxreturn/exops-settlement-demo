"""Settlement pipeline — one tick: fetch feed -> resolve every market -> record + alert.

Resilient by design: if the feed fetch fails we alert and abort the whole run, so nothing
is ever settled on missing/partial data (fail closed). Markets that can't be resolved
cleanly are flagged for human review instead of guessed.

ponytail: this is one run_once() tick. Scheduling is orthogonal — wrap it in an Airflow /
Prefect DAG or a cron/systemd timer; the settlement logic doesn't change.
"""
import alerts
import audit
from rules import resolve


def run_once(markets: list[dict], fetch_events, feed_url: str, audit_path: str) -> dict:
    try:
        events = {e["event_id"]: e for e in fetch_events(feed_url)}
    except Exception as e:                              # feed down -> fail closed, settle nothing
        alerts.alert("error", f"feed fetch failed, aborting run: {e}")
        return {"settled": 0, "void": 0, "review": 0, "error": str(e)}

    counts = {"settle": 0, "void": 0, "review": 0}
    for m in markets:
        decision, reason = resolve(m, events.get(m["event_id"]))
        counts[decision] += 1
        audit.record(audit_path, {"market_id": m["market_id"], "decision": decision, "reason": reason})
        if decision == "review":
            alerts.alert("warn", f"market {m['market_id']} needs review: {reason}")
    return {"settled": counts["settle"], "void": counts["void"], "review": counts["review"]}
