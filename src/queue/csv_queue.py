"""Minimal CSV content queue; no external account or service is required."""
import csv
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIELDS = ["content_id", "topic", "verified_facts", "source_url", "language", "status", "generated_script", "notes"]


def queue_path():
    path = Path(os.getenv("CONTENT_QUEUE_PATH", "data/content_queue.csv"))
    return path if path.is_absolute() else ROOT / path


def validate_content_id(content_id):
    value = str(content_id or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("content_id must contain only letters, numbers, underscores, or hyphens.")
    return value


def load_pending_items(path=None):
    path = Path(path or queue_path())
    if not path.exists():
        raise FileNotFoundError(f"Queue not found: {path}. Copy examples/content_queue.example.csv to data/content_queue.csv.")
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    pending = []
    seen = set()
    for row in rows:
        status = (row.get("status") or "PENDING").strip().upper()
        if status not in {"PENDING", "RETRY"}:
            continue
        item_id = validate_content_id(row.get("content_id"))
        if item_id in seen:
            raise ValueError(f"Duplicate content_id in queue: {item_id}")
        seen.add(item_id)
        if not (row.get("topic") or "").strip():
            raise ValueError(f"Missing topic for {item_id}")
        facts = [fact.strip() for fact in re.split(r"[\n;]+", row.get("verified_facts") or "") if fact.strip()]
        if not facts:
            raise ValueError(f"No reviewed verified_facts supplied for {item_id}")
        row["content_id"], row["facts"] = item_id, facts
        pending.append(row)
    return pending
