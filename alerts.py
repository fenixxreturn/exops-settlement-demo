"""Alerting hook. Production wires this to Telegram / PagerDuty / a webhook;
the demo captures alerts in-memory and prints them so tests can assert on them.
ponytail: single sink is enough here — swap `_emit` for a real dispatcher in prod."""
sent: list[tuple[str, str]] = []


def alert(level: str, msg: str) -> None:
    sent.append((level, msg))
    print(f"[ALERT:{level}] {msg}")
