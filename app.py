"""
Bot Builder – Intent-Based Automation

A Streamlit application for analyzing customer support conversation transcripts,
extracting intents using LLM, and generating automation-ready draft flows.

Usage:
    cd intent_bot
    streamlit run app.py

Author: Bot Builder Team
"""

import sys
from pathlib import Path

# Add the intent_bot directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st

from ui.styles import inject_custom_css
from ui.pages import (
    upload_call_logs_page,
    transcript_input_page,
    intent_selection_page,
    flow_display_page,
    system_prompt_display_page,
    call_logs_page,
    call_log_view_page,
    aggregate_intents_page,
)
from utils.persistence import init_session_state, get_session_value, set_session_value


def configure_page() -> None:
    """Configure Streamlit page settings."""
    st.set_page_config(
        page_title="Bot Builder – Intent-Based Automation",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="collapsed",
        menu_items={
            "Get Help": None,
            "Report a bug": None,
            "About": "# Bot Builder\nAI-powered intent extraction and automation flow generation."
        }
    )


def main() -> None:
    """Main application entry point."""
    # Configure page (must be first Streamlit command)
    configure_page()
    
    # Initialize session state
    init_session_state()
    
    # Inject custom CSS
    inject_custom_css()

    # Sidebar navigation
    with st.sidebar:
        st.markdown("### Navigation")
        nav = st.radio(
            "Go to",
            ["Upload Call Logs", "Analyze Transcript", "Call Logs Library", "Intent Analytics"],
            label_visibility="collapsed",
        )
    page_map = {
        "Upload Call Logs": "upload",
        "Analyze Transcript": "transcript_input",
        "Call Logs Library": "call_logs",
        "Intent Analytics": "analytics",
    }
    chosen = page_map.get(nav, get_session_value("current_page", "transcript_input"))
    # Keep sub-pages (e.g. call_log_view, intent_selection, flow_display, system_prompt_display) when same section is selected
    current_page_state = get_session_value("current_page")
    analysis_sub_pages = ["intent_selection", "flow_display", "system_prompt_display"]
    if current_page_state == "call_log_view" and nav == "Call Logs Library":
        current_page = "call_log_view"
    elif current_page_state in analysis_sub_pages and nav == "Analyze Transcript":
        current_page = current_page_state
    else:
        current_page = chosen
    set_session_value("current_page", current_page)

    # Route to appropriate page
    if current_page == "upload":
        upload_call_logs_page()
    elif current_page == "transcript_input":
        transcript_input_page()
    elif current_page == "intent_selection":
        intent_selection_page()
    elif current_page == "flow_display":
        flow_display_page()
    elif current_page == "system_prompt_display":
        system_prompt_display_page()
    elif current_page == "call_logs":
        call_logs_page()
    elif current_page == "call_log_view":
        call_log_view_page()
    elif current_page == "analytics":
        aggregate_intents_page()
    else:
        transcript_input_page()


if __name__ == "__main__":
    main()
