"""CRUD and query operations for call logs and intents (Redis backend)."""

import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, List, Optional

from models.intent_models import Intent

from db.schema import get_client, init_db

# Redis key prefixes
CALL_LOG = "call_log:"
CALL_LOGS_BY_DATE = "call_logs:by_date"
CALL_LOG_NEXT_ID = "call_log:next_id"
EXTRACTION = "extraction:"
EXTRACTIONS_CALL_LOG = "extractions:call_log:"
EXTRACTION_NEXT_ID = "extraction:next_id"
INTENT = "intent:"
INTENTS_EXTRACTION = "intents:extraction:"
INTENT_NEXT_ID = "intent:next_id"


def _redis(client=None):
    return client or get_client()


def _ensure_db() -> None:
    init_db()


def insert_call_log(
    transcript_text: str,
    source_file: str,
    metadata: Optional[dict] = None,
    db_path: Optional[Path] = None,
) -> int:
    """Insert a call log and return its id."""
    _ensure_db()
    r = _redis()
    call_log_id = r.incr(CALL_LOG_NEXT_ID)
    created_at = datetime.now().isoformat()
    score = datetime.now().timestamp()
    meta_json = json.dumps(metadata) if metadata else ""
    key = f"{CALL_LOG}{call_log_id}"
    r.hset(key, mapping={
        "source_file": source_file,
        "transcript_text": transcript_text,
        "created_at": created_at,
        "metadata": meta_json,
    })
    r.zadd(CALL_LOGS_BY_DATE, {str(call_log_id): score})
    return call_log_id


def list_call_logs(
    limit: int = 100,
    offset: int = 0,
    db_path: Optional[Path] = None,
) -> List[dict]:
    """List call logs with optional pagination. Newest first."""
    _ensure_db()
    r = _redis()
    ids = r.zrevrange(CALL_LOGS_BY_DATE, offset, offset + limit - 1)
    result = []
    for id_str in ids:
        key = f"{CALL_LOG}{id_str}"
        data = r.hgetall(key)
        if not data:
            continue
        result.append({
            "id": int(id_str),
            "source_file": data.get("source_file", ""),
            "transcript_text": data.get("transcript_text", ""),
            "created_at": data.get("created_at", ""),
            "metadata": json.loads(data["metadata"]) if data.get("metadata") else None,
        })
    return result


def get_call_log(call_log_id: int, db_path: Optional[Path] = None) -> Optional[dict]:
    """Get a single call log by id."""
    _ensure_db()
    r = _redis()
    key = f"{CALL_LOG}{call_log_id}"
    data = r.hgetall(key)
    if not data:
        return None
    return {
        "id": call_log_id,
        "source_file": data.get("source_file", ""),
        "transcript_text": data.get("transcript_text", ""),
        "created_at": data.get("created_at", ""),
        "metadata": json.loads(data["metadata"]) if data.get("metadata") else None,
    }


def delete_call_log(call_log_id: int, db_path: Optional[Path] = None) -> bool:
    """Delete a call log and its extractions/intents (cascade)."""
    _ensure_db()
    r = _redis()
    key = f"{CALL_LOG}{call_log_id}"
    if not r.exists(key):
        return False
    ext_key = f"{EXTRACTIONS_CALL_LOG}{call_log_id}"
    extraction_ids = r.zrevrange(ext_key, 0, -1)
    for ext_id in extraction_ids:
        intent_ids = r.lrange(f"{INTENTS_EXTRACTION}{ext_id}", 0, -1)
        for iid in intent_ids:
            r.delete(f"{INTENT}{iid}")
        r.delete(f"{INTENTS_EXTRACTION}{ext_id}")
        r.delete(f"{EXTRACTION}{ext_id}")
    r.delete(ext_key)
    r.delete(key)
    r.zrem(CALL_LOGS_BY_DATE, str(call_log_id))
    return True


def insert_extraction_and_intents(
    call_log_id: int,
    intents: List[Intent],
    extraction_timestamp: Optional[datetime] = None,
    db_path: Optional[Path] = None,
) -> int:
    """Insert an intent extraction record and all intents. Returns extraction_id."""
    _ensure_db()
    r = _redis()
    ts = extraction_timestamp or datetime.now()
    ts_iso = ts.isoformat()
    score = ts.timestamp()
    extraction_id = r.incr(EXTRACTION_NEXT_ID)
    r.hset(f"{EXTRACTION}{extraction_id}", mapping={
        "call_log_id": str(call_log_id),
        "extraction_timestamp": ts_iso,
    })
    r.zadd(f"{EXTRACTIONS_CALL_LOG}{call_log_id}", {str(extraction_id): score})
    for intent in intents:
        intent_id = r.incr(INTENT_NEXT_ID)
        r.hset(f"{INTENT}{intent_id}", mapping={
            "extraction_id": str(extraction_id),
            "name": intent.name,
            "description": intent.description,
            "complexity": intent.complexity,
            "feasibility_score": str(intent.feasibility_score),
            "sample_queries": json.dumps(intent.sample_queries),
            "high_level_steps": json.dumps(intent.high_level_steps),
        })
        r.rpush(f"{INTENTS_EXTRACTION}{extraction_id}", intent_id)
    return extraction_id


def list_extractions_for_call_log(
    call_log_id: int,
    db_path: Optional[Path] = None,
) -> List[dict]:
    """List intent extractions for a call log, each with its intents. Newest first."""
    _ensure_db()
    r = _redis()
    ext_key = f"{EXTRACTIONS_CALL_LOG}{call_log_id}"
    extraction_ids = r.zrevrange(ext_key, 0, -1)
    result = []
    for ext_id in extraction_ids:
        ext_data = r.hgetall(f"{EXTRACTION}{ext_id}")
        if not ext_data:
            continue
        intent_ids = r.lrange(f"{INTENTS_EXTRACTION}{ext_id}", 0, -1)
        intents = []
        for iid in intent_ids:
            i = r.hgetall(f"{INTENT}{iid}")
            if not i:
                continue
            intents.append({
                "id": int(iid),
                "name": i.get("name", ""),
                "description": i.get("description", ""),
                "complexity": i.get("complexity", ""),
                "feasibility_score": int(i.get("feasibility_score", 0)),
                "sample_queries": json.loads(i.get("sample_queries", "[]")),
                "high_level_steps": json.loads(i.get("high_level_steps", "[]")),
            })
        result.append({
            "id": int(ext_id),
            "extraction_timestamp": ext_data.get("extraction_timestamp", ""),
            "intents": intents,
        })
    return result


def _all_extraction_ids(r) -> List[tuple]:
    """Return list of (extraction_id, extraction_timestamp) for all extractions."""
    out = []
    call_log_ids = r.zrevrange(CALL_LOGS_BY_DATE, 0, -1)
    for cid in call_log_ids:
        ext_ids = r.zrange(f"{EXTRACTIONS_CALL_LOG}{cid}", 0, -1)
        for eid in ext_ids:
            data = r.hgetall(f"{EXTRACTION}{eid}")
            if data:
                out.append((eid, data.get("extraction_timestamp", "")))
    return out


def _date_in_range(ts_iso: str, date_from: Optional[str], date_to: Optional[str]) -> bool:
    if not date_from and not date_to:
        return True
    try:
        # ts_iso can be "2025-02-26T12:00:00" or "2025-02-26 12:00:00"
        ts = ts_iso.replace("T", " ").split(".")[0]
        if date_from and ts < date_from:
            return False
        if date_to:
            end = date_to + " 23:59:59" if " " not in date_to else date_to
            if ts > end:
                return False
        return True
    except Exception:
        return True


def get_aggregate_intent_counts(
    limit: int = 50,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> List[dict]:
    """Return intent name and count, ordered by count descending."""
    _ensure_db()
    r = _redis()
    counts: dict[str, int] = defaultdict(int)
    for ext_id, ts_iso in _all_extraction_ids(r):
        if not _date_in_range(ts_iso, date_from, date_to):
            continue
        intent_ids = r.lrange(f"{INTENTS_EXTRACTION}{ext_id}", 0, -1)
        for iid in intent_ids:
            data = r.hgetall(f"{INTENT}{iid}")
            if data:
                name = data.get("name", "")
                if name:
                    counts[name] += 1
    sorted_items = sorted(counts.items(), key=lambda x: -x[1])[:limit]
    return [{"name": k, "count": v} for k, v in sorted_items]


def _period(ts_iso: str, group_by: str) -> str:
    """Return 'YYYY-MM-DD' or 'YYYY-MM' from extraction_timestamp."""
    try:
        ts = ts_iso.replace("T", " ").split(".")[0]
        if group_by == "month":
            return ts[:7]
        return ts[:10]
    except Exception:
        return ""


def get_intent_trends(
    group_by: str = "day",
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    limit: int = 100,
    db_path: Optional[Path] = None,
) -> List[dict]:
    """Return intent counts grouped by time period. List of {period, name, count}."""
    _ensure_db()
    r = _redis()
    trends: dict[tuple, int] = defaultdict(int)
    for ext_id, ts_iso in _all_extraction_ids(r):
        if not _date_in_range(ts_iso, date_from, date_to):
            continue
        period = _period(ts_iso, group_by)
        if not period:
            continue
        intent_ids = r.lrange(f"{INTENTS_EXTRACTION}{ext_id}", 0, -1)
        for iid in intent_ids:
            data = r.hgetall(f"{INTENT}{iid}")
            if data:
                name = data.get("name", "")
                if name:
                    trends[(period, name)] += 1
    sorted_items = sorted(
        [{"period": p, "name": n, "count": c} for (p, n), c in trends.items()],
        key=lambda x: (x["period"], x["count"]),
        reverse=True,
    )[:limit]
    return sorted_items
