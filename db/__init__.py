"""Database layer for call logs and intent storage."""

from db.schema import get_db_path, init_db
from db.operations import (
    insert_call_log,
    list_call_logs,
    get_call_log,
    delete_call_log,
    insert_extraction_and_intents,
    list_extractions_for_call_log,
    get_aggregate_intent_counts,
    get_intent_trends,
)

__all__ = [
    "get_db_path",
    "init_db",
    "insert_call_log",
    "list_call_logs",
    "get_call_log",
    "delete_call_log",
    "insert_extraction_and_intents",
    "list_extractions_for_call_log",
    "get_aggregate_intent_counts",
    "get_intent_trends",
]
