"""Settlement rule engine — the core operational logic.
Turns a market + its feed event into a settlement decision with a human-readable reason.
Anything ambiguous is routed to REVIEW, never auto-settled — that's the ExOps safety rule."""

DECISIONS = ("settle", "void", "review")


def resolve(market: dict, event: dict | None) -> tuple[str, str]:
    """market = {market_id, event_id, outcome_yes}; event = normalized feed event (or None)."""
    if not event or event.get("event_id") != market["event_id"]:
        return "review", "no matching event data in feed"
    status = event.get("status")
    if status == "cancelled":
        return "void", "event cancelled -> refund"
    if status != "final":
        return "review", f"event not final (status={status!r})"
    winner = event.get("winner")
    if winner is None:
        return "review", "final but no winner reported"
    outcome = "YES" if winner == market["outcome_yes"] else "NO"
    return "settle", f"outcome={outcome} (winner={winner!r})"
