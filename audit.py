"""Append-only audit trail (JSONL) — every settlement decision is logged for the
regulatory/observability requirement. Never mutated, only appended."""
import json
import os
import time


def record(path: str, entry: dict) -> dict:
    entry = {**entry, "ts": time.time()}
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    return entry


def read_all(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
