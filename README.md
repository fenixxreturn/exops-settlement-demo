# ExOps Settlement Pipeline — demo

A compact, runnable settlement pipeline for a prediction-market / exchange-operations team:
pull an external outcome feed, resolve each market with an auditable rule engine, and
**fail closed** — a bad or missing feed settles nothing and raises an alert instead of guessing.

## What maps to what

| ExOps requirement | Where it lives |
|---|---|
| Automated pipelines for market processes (Python) | `pipeline.py` — `run_once()`: fetch → resolve → record + alert |
| Integrate external data feeds (sports / gov / market APIs) | `feeds.py` — pluggable REST source, normalized to one shape |
| REST API connections | `feeds.py` (`requests`, raises on HTTP error so we can fail closed) |
| Verify outcomes / detect edge cases / draft settlement rules | `rules.py` — settle / void / **review**; anything ambiguous routes to human review |
| Monitor health, address failures | `pipeline.py` aborts the run on feed failure; `alerts.py` fires |
| Observability: logging, alerting, audit trails | `alerts.py` + `audit.py` (append-only JSONL) |

## Run

```bash
pip install -r requirements.txt
pytest -q          # 3 tests: rule coverage, happy-path + audit, feed-failure fails closed
```

## Design notes (deliberate scope)

- **Fail closed** is the core safety rule: missing/partial feed data never auto-settles — it
  alerts and aborts, and unresolved markets are flagged for review, never guessed.
- Every decision hits the append-only audit trail (`audit.py`) for the regulatory requirement.
- `run_once()` is one tick; scheduling is orthogonal — wrap it in an **Airflow / Prefect DAG**
  or a cron/systemd timer without touching the settlement logic. Marked in-code.
- Alert sink is a single hook; production points it at Telegram / PagerDuty / a webhook.

Built to demonstrate the exact Python-automation + feed-integration + settlement + observability the role calls for.
