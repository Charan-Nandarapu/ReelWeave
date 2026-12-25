"""Local CSV queue with user-defined content IDs."""
import csv,os,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def queue_path():
    p=Path(os.getenv("CONTENT_QUEUE_PATH","data/content_queue.csv")); return p if p.is_absolute() else ROOT/p
def validate_content_id(value):
    value=str(value or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]+",value): raise ValueError("content_id must contain only letters, numbers, underscores or hyphens.")
    return value
def load_pending_items(path=None):
    path=Path(path or queue_path())
    if not path.exists(): raise FileNotFoundError(f"Queue not found: {path}. Copy the example CSV into data/content_queue.csv.")
    with path.open(newline="",encoding="utf-8-sig") as f: rows=list(csv.DictReader(f))
    pending=[]; seen=set()
    for row in rows:
        if (row.get("status") or "PENDING").strip().upper() not in {"PENDING","RETRY"}: continue
        cid=validate_content_id(row.get("content_id"))
        if cid in seen: raise ValueError(f"Duplicate content_id: {cid}")
        seen.add(cid)
        if not (row.get("topic") or "").strip(): raise ValueError(f"Missing topic for {cid}")
        facts=[x.strip() for x in re.split(r"[\n;]+",row.get("verified_facts") or "") if x.strip()]
        if not facts: raise ValueError(f"No reviewed facts supplied for {cid}")
        row["content_id"],row["facts"]=cid,facts; pending.append(row)
    return pending
