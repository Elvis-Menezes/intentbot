"""Parse call log files (TXT, CSV, JSON) into normalized transcript text."""

import csv
import json
import re
from io import StringIO, TextIOWrapper
from typing import Any, List, Optional, Tuple


# TXT: lines like [HH:MM:SS] Agent: ... or [HH:MM:SS] Customer: ...
TIMESTAMP_LINE = re.compile(r"^\[(\d{2}:\d{2}:\d{2})\]\s*(\w+):\s*(.*)$", re.IGNORECASE)


def parse_txt(content: str) -> str:
    """Parse TXT transcript. Expects lines like [HH:MM:SS] Agent: ... or [HH:MM:SS] Customer: ...
    Returns normalized transcript string (same format as input for valid lines; invalid lines skipped).
    """
    lines = content.strip().split("\n")
    out: List[str] = []
    for line in lines:
        line = line.rstrip()
        if not line:
            continue
        if TIMESTAMP_LINE.match(line):
            out.append(line)
    return "\n".join(out) if out else ""


def parse_csv(
    content: str,
    timestamp_column: str = "timestamp",
    speaker_column: str = "speaker",
    text_column: str = "text",
    delimiter: str = ",",
    text_column_required_only: bool = False,
) -> str:
    """Parse CSV. If text_column_required_only is True, only the text column is required;
    timestamp and speaker use defaults when missing. Otherwise all three columns are required."""
    reader = csv.DictReader(StringIO(content), delimiter=delimiter)
    rows = list(reader)
    if not rows:
        return ""
    first = rows[0]
    key_map = {k.strip().lower(): k for k in first.keys()}
    txt_key = _find_key(key_map, text_column)
    if not txt_key:
        raise ValueError(
            f"CSV must have a column for transcript text (e.g. '{text_column}'). Found: {list(first.keys())}"
        )
    ts_key = _find_key(key_map, timestamp_column)
    sp_key = _find_key(key_map, speaker_column)
    if not text_column_required_only and (not ts_key or not sp_key):
        raise ValueError(
            f"CSV must have columns for timestamp, speaker, and text. Found: {list(first.keys())}"
        )
    out = []
    for r in rows:
        txt = (r.get(txt_key) or "").strip()
        if not txt:
            continue
        ts = (r.get(ts_key) or "").strip() if ts_key else ""
        sp = (r.get(sp_key) or "").strip() if sp_key else ""
        if not ts:
            ts = "00:00:00"
        elif len(ts) == 5 and ":" in ts:
            ts = "00:" + ts
        if not sp:
            sp = "Speaker"
        out.append(f"[{ts}] {sp}: {txt}")
    return "\n".join(out)


def _find_key(key_map: dict, name: str) -> Optional[str]:
    """Return original key from key_map for given name (case-insensitive)."""
    lower = name.lower().strip()
    for k, orig in key_map.items():
        if k == lower:
            return orig
    return None


def parse_json(
    content: str,
    timestamp_key: str = "timestamp",
    speaker_key: str = "speaker",
    text_key: str = "text",
    array_key: Optional[str] = None,
) -> str:
    """Parse JSON. Expects array of objects with timestamp, speaker, text (keys configurable).
    If array_key is set, the array is at data[array_key]; otherwise data must be the array.
    """
    data = json.loads(content)
    if array_key is not None:
        if isinstance(data, dict) and array_key in data:
            items = data[array_key]
        else:
            raise ValueError(f"JSON must have key '{array_key}' containing an array. Got keys: {list(data.keys()) if isinstance(data, dict) else 'root is not dict'}")
    else:
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict):
            # Single object
            items = [data]
        else:
            raise ValueError("JSON must be an array of message objects or an object with an array.")
    out = []
    for obj in items:
        if not isinstance(obj, dict):
            continue
        ts = str(obj.get(timestamp_key) or "00:00:00").strip()
        sp = str(obj.get(speaker_key) or "Speaker").strip()
        txt = str(obj.get(text_key) or "").strip()
        if not txt:
            continue
        if len(ts) == 5 and ":" in ts:
            ts = "00:" + ts
        out.append(f"[{ts}] {sp}: {txt}")
    return "\n".join(out)


def _csv_has_call_transcript(content: str, delimiter: str = ",") -> bool:
    """Return True if the CSV has a column named call_transcript (case-insensitive)."""
    reader = csv.DictReader(StringIO(content), delimiter=delimiter)
    rows = list(reader)
    if not rows:
        return False
    key_map = {k.strip().lower(): k for k in rows[0].keys()}
    return _find_key(key_map, "call_transcript") is not None


def parse_file(
    filename: str,
    content: str,
    csv_timestamp: str = "timestamp",
    csv_speaker: str = "speaker",
    csv_text: str = "text",
    json_timestamp: str = "timestamp",
    json_speaker: str = "speaker",
    json_text: str = "text",
    json_array_key: Optional[str] = None,
) -> str:
    """Dispatch by file extension. Returns normalized transcript text.
    For CSV: if a column named call_transcript exists, only that column is required
    (timestamp/speaker optional; start_time and agent_name used when present).
    Raises ValueError on parse error or unsupported format.
    """
    lower = filename.lower()
    if lower.endswith(".txt"):
        return parse_txt(content)
    if lower.endswith(".csv"):
        if _csv_has_call_transcript(content):
            return parse_csv(
                content,
                timestamp_column="start_time",
                speaker_column="agent_name",
                text_column="call_transcript",
                text_column_required_only=True,
            )
        return parse_csv(
            content,
            timestamp_column=csv_timestamp,
            speaker_column=csv_speaker,
            text_column=csv_text,
        )
    if lower.endswith(".json"):
        return parse_json(
            content,
            timestamp_key=json_timestamp,
            speaker_key=json_speaker,
            text_key=json_text,
            array_key=json_array_key,
        )
    raise ValueError(f"Unsupported file format: {filename}. Use .txt, .csv, or .json")
