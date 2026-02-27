"""Session state persistence utilities for the Bot Builder application."""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import streamlit as st

from models.intent_models import Intent, AutomationFlow, SessionState


# Default session state values
DEFAULT_SESSION_STATE = {
    "transcript": None,
    "intents": None,
    "selected_intent_index": None,
    "automation_flow": None,
    "system_prompt_output": None,
    "current_page": "transcript_input",
    "is_loading": False,
    "error_message": None,
    "call_log_view_id": None,
    "call_log_id_for_save": None,
}

# Session file location
SESSION_FILE_PATH = Path(__file__).parent.parent / "session_data.json"


def init_session_state() -> None:
    """Initialize session state with default values if not present."""
    for key, default_value in DEFAULT_SESSION_STATE.items():
        if key not in st.session_state:
            st.session_state[key] = default_value


def get_session_value(key: str, default: Any = None) -> Any:
    """Get a value from session state.
    
    Args:
        key: The session state key to retrieve.
        default: Default value if key doesn't exist.
        
    Returns:
        The session state value or default.
    """
    return st.session_state.get(key, default)


def set_session_value(key: str, value: Any) -> None:
    """Set a value in session state.
    
    Args:
        key: The session state key to set.
        value: The value to store.
    """
    st.session_state[key] = value


def save_session_to_file(filepath: Optional[str] = None) -> bool:
    """Save current session state to a JSON file.
    
    Args:
        filepath: Optional custom file path. Uses default if not provided.
        
    Returns:
        True if save was successful, False otherwise.
    """
    try:
        save_path = Path(filepath) if filepath else SESSION_FILE_PATH
        
        # Convert intents to dictionaries if they exist
        intents_data = None
        if st.session_state.get("intents"):
            intents_data = [
                intent.model_dump() if isinstance(intent, Intent) else intent
                for intent in st.session_state["intents"]
            ]
        
        # Convert automation flow to dictionary if it exists
        flow_data = None
        if st.session_state.get("automation_flow"):
            flow = st.session_state["automation_flow"]
            flow_data = flow.model_dump() if isinstance(flow, AutomationFlow) else flow
        
        # Build session state model
        session_data = SessionState(
            transcript=st.session_state.get("transcript"),
            intents=[Intent(**i) for i in intents_data] if intents_data else None,
            selected_intent_index=st.session_state.get("selected_intent_index"),
            automation_flow=AutomationFlow(**flow_data) if flow_data else None,
            current_page=st.session_state.get("current_page", "transcript_input"),
            saved_at=datetime.now()
        )
        
        # Write to file
        save_path.parent.mkdir(parents=True, exist_ok=True)
        with open(save_path, "w", encoding="utf-8") as f:
            f.write(session_data.model_dump_json(indent=2))
        
        return True
        
    except Exception as e:
        st.error(f"Failed to save session: {str(e)}")
        return False


def load_session_from_file(filepath: Optional[str] = None) -> bool:
    """Load session state from a JSON file.
    
    Args:
        filepath: Optional custom file path. Uses default if not provided.
        
    Returns:
        True if load was successful, False otherwise.
    """
    try:
        load_path = Path(filepath) if filepath else SESSION_FILE_PATH
        
        if not load_path.exists():
            return False
        
        with open(load_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Parse with Pydantic model
        session_data = SessionState.model_validate(data)
        
        # Restore to session state
        st.session_state["transcript"] = session_data.transcript
        st.session_state["intents"] = session_data.intents
        st.session_state["selected_intent_index"] = session_data.selected_intent_index
        st.session_state["automation_flow"] = session_data.automation_flow
        st.session_state["current_page"] = session_data.current_page
        
        return True
        
    except Exception as e:
        st.error(f"Failed to load session: {str(e)}")
        return False


def clear_session() -> None:
    """Clear all session state values to defaults."""
    for key, default_value in DEFAULT_SESSION_STATE.items():
        st.session_state[key] = default_value


def delete_saved_session(filepath: Optional[str] = None) -> bool:
    """Delete the saved session file.
    
    Args:
        filepath: Optional custom file path. Uses default if not provided.
        
    Returns:
        True if deletion was successful or file didn't exist, False on error.
    """
    try:
        delete_path = Path(filepath) if filepath else SESSION_FILE_PATH
        
        if delete_path.exists():
            delete_path.unlink()
        
        return True
        
    except Exception as e:
        st.error(f"Failed to delete session file: {str(e)}")
        return False


def has_saved_session(filepath: Optional[str] = None) -> bool:
    """Check if a saved session file exists.
    
    Args:
        filepath: Optional custom file path. Uses default if not provided.
        
    Returns:
        True if session file exists, False otherwise.
    """
    check_path = Path(filepath) if filepath else SESSION_FILE_PATH
    return check_path.exists()


def get_saved_session_info(filepath: Optional[str] = None) -> Optional[dict]:
    """Get information about the saved session without loading it.
    
    Args:
        filepath: Optional custom file path. Uses default if not provided.
        
    Returns:
        Dictionary with session info or None if no session exists.
    """
    try:
        check_path = Path(filepath) if filepath else SESSION_FILE_PATH
        
        if not check_path.exists():
            return None
        
        with open(check_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        intent_count = len(data.get("intents", []) or [])
        
        return {
            "saved_at": data.get("saved_at"),
            "current_page": data.get("current_page"),
            "has_transcript": bool(data.get("transcript")),
            "intent_count": intent_count,
            "has_selected_intent": data.get("selected_intent_index") is not None,
            "has_flow": data.get("automation_flow") is not None,
        }
        
    except Exception:
        return None
