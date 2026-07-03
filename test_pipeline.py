"""Runnable proof the settlement logic is correct and fails safe.
The money-critical paths (resolve outcomes, never settle on bad data) each have a check."""
import alerts
import audit
from pipeline import run_once
from rules import resolve


def test_rules_cover_settle_void_review():
    m = {"market_id": "m1", "event_id": "e1", "outcome_yes": "home"}
    assert resolve(m, {"event_id": "e1", "status": "final", "winner": "home"})[0] == "settle"
    assert resolve(m, {"event_id": "e1", "status": "final", "winner": "away"})[0] == "settle"   # settles NO
    assert resolve(m, {"event_id": "e1", "status": "cancelled"})[0] == "void"
    assert resolve(m, {"event_id": "e1", "status": "scheduled"})[0] == "review"
    assert resolve(m, {"event_id": "e1", "status": "final", "winner": None})[0] == "review"
    assert resolve(m, None)[0] == "review"                          # no data -> never guess


def test_pipeline_happy_path_and_audit(tmp_path):
    ap = str(tmp_path / "audit.jsonl")
    markets = [{"market_id": "m1", "event_id": "e1", "outcome_yes": "home"},
               {"market_id": "m2", "event_id": "e2", "outcome_yes": "home"}]
    feed = lambda url: [{"event_id": "e1", "status": "final", "winner": "home"},
                        {"event_id": "e2", "status": "scheduled"}]
    res = run_once(markets, feed, "http://feed", ap)
    assert res["settled"] == 1 and res["review"] == 1
    assert len(audit.read_all(ap)) == 2                            # every decision audited


def test_feed_failure_settles_nothing(tmp_path):
    ap = str(tmp_path / "a.jsonl")
    alerts.sent.clear()

    def boom(url):
        raise RuntimeError("feed 500")

    res = run_once([{"market_id": "m1", "event_id": "e1", "outcome_yes": "home"}], boom, "http://feed", ap)
    assert res.get("error") and res["settled"] == 0                # fail closed
    assert any(level == "error" for level, _ in alerts.sent)       # alerted
    assert audit.read_all(ap) == []                                # nothing settled on bad data
