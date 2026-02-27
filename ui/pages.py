"""Page layouts for the Bot Builder application."""

from typing import Optional
import json
import streamlit as st

from models.intent_models import Intent, AutomationFlow, SystemPromptOutput
from llm.client import is_mock_mode
from llm.intent_extractor import extract_intents
from llm.flow_generator import generate_flow
from llm.system_prompt_generator import generate_system_prompt, validate_system_prompt_safety
from ui.components import (
    render_app_header,
    render_page_header,
    render_info_banner,
    render_intent_card,
    render_flow_display,
    render_loading_skeleton,
    render_empty_state,
    render_system_prompt_display,
    render_confidence_indicator,
    render_validation_results,
    render_deployment_buttons,
)
from utils.persistence import (
    save_session_to_file,
    load_session_from_file,
    has_saved_session,
    get_saved_session_info,
    get_session_value,
    set_session_value,
)
from utils.transcript_parser import parse_file
from db import (
    init_db,
    insert_call_log,
    list_call_logs,
    get_call_log,
    delete_call_log,
    insert_extraction_and_intents,
    list_extractions_for_call_log,
    get_aggregate_intent_counts,
    get_intent_trends,
)


# Sample transcript for demo
SAMPLE_TRANSCRIPT = """[00:00:04] Agent: Hello, thank you for calling TechSupport. My name is Sarah. How can I help you today?
[00:00:08] Customer: Hi Sarah, I placed an order last week and I still haven't received it. Order number is 4521.
[00:00:15] Agent: I'm sorry to hear that. Let me look up your order for you. Can you please confirm your email address?
[00:00:22] Customer: Sure, it's john.doe@email.com
[00:00:28] Agent: Thank you. I can see your order #4521. It shows it was shipped on Monday and should arrive by tomorrow.
[00:00:36] Customer: Oh okay, that's good to know. Also, I wanted to ask about your premium plan pricing.
[00:00:42] Agent: Of course! Our premium plan is $29.99 per month, or $249.99 annually which saves you about 30%.
[00:00:51] Customer: That sounds interesting. What features are included?
[00:00:55] Agent: The premium plan includes unlimited storage, priority support, and advanced analytics.
[00:01:02] Customer: Great. One more thing - if I'm not satisfied, can I get a refund?
[00:01:08] Agent: Absolutely! We have a 30-day money-back guarantee. If you're not satisfied, just let us know and we'll process a full refund.
[00:01:18] Customer: Perfect. I'd also like to book an appointment with your technical team for next Tuesday.
[00:01:25] Agent: I can help with that. What time works best for you? We have slots available at 10 AM, 2 PM, and 4 PM.
[00:01:33] Customer: 2 PM would be great.
[00:01:36] Agent: Done! I've booked you for Tuesday at 2 PM. You'll receive a confirmation email shortly.
[00:01:43] Customer: Thank you so much for your help!
[00:01:46] Agent: You're welcome! Is there anything else I can help you with today?
[00:01:50] Customer: No, that's all. Have a great day!
[00:01:53] Agent: You too! Thank you for calling TechSupport. Goodbye!"""


def upload_call_logs_page() -> None:
    """Render the call logs upload page."""
    render_app_header()
    render_page_header(
        title="Upload Call Logs",
        subtitle="Upload transcript files (TXT, CSV, JSON) to store in your call log library."
    )
    st.markdown("**Supported formats:**")
    st.markdown("- **TXT:** Lines like `[HH:MM:SS] Agent: ...` / `[HH:MM:SS] Customer: ...`")
    st.markdown("- **CSV:** Column `call_transcript` (required). Optional: `start_time`, `agent_name`. Or columns `timestamp`, `speaker`, `text`.")
    st.markdown("- **JSON:** Array of objects with `timestamp`, `speaker`, `text`")
    st.markdown("---")

    uploaded = st.file_uploader(
        "Choose files",
        type=["txt", "csv", "json"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    if uploaded:
        run_extraction = st.checkbox("Run intent extraction after saving", value=True)
        if st.button("Save to library", type="primary"):
            init_db()
            success_count = 0
            errors = []
            saved_logs = []
            for f in uploaded:
                try:
                    content = f.getvalue().decode("utf-8", errors="replace")
                    transcript = parse_file(f.name, content)
                    if not transcript.strip():
                        errors.append(f"{f.name}: No valid transcript lines found.")
                        continue
                    call_log_id = insert_call_log(transcript_text=transcript, source_file=f.name)
                    success_count += 1
                    if run_extraction:
                        saved_logs.append((call_log_id, transcript))
                except ValueError as e:
                    errors.append(f"{f.name}: {e}")
                except Exception as e:
                    errors.append(f"{f.name}: {e}")
            if success_count:
                st.success(f"Saved {success_count} call log(s) to the library.")
            for err in errors:
                st.error(err)
            if success_count and run_extraction and saved_logs:
                with st.spinner("Extracting intents from uploaded call(s)..."):
                    last_id, last_transcript = saved_logs[-1]
                    try:
                        result = extract_intents(last_transcript)
                        if result.intents:
                            insert_extraction_and_intents(last_id, result.intents, result.extraction_timestamp)
                            set_session_value("transcript", last_transcript)
                            set_session_value("intents", result.intents)
                            set_session_value("selected_intent_index", None)
                            set_session_value("current_page", "intent_selection")
                            st.success(f"Intents extracted. {len(result.intents)} intent(s) found.")
                        else:
                            st.info("Saved. No intents found in the last transcript.")
                    except Exception as e:
                        st.warning(f"Saved but extraction failed: {e}")
            if success_count:
                st.rerun()


def transcript_input_page() -> None:
    """Render the transcript input page."""
    render_app_header()
    render_page_header(
        title="Analyze Conversation",
        subtitle="Paste a customer support transcript to automatically extract intents for automation."
    )
    
    # Show demo mode banner if applicable
    if is_mock_mode():
        render_info_banner(
            "Running in demo mode – Connect your OpenAI API key for live extraction.",
            "🔧"
        )
    
    # Check for saved session
    if has_saved_session():
        session_info = get_saved_session_info()
        if session_info:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.info(f"📁 You have a saved session from {session_info.get('saved_at', 'earlier')}. "
                       f"({session_info.get('intent_count', 0)} intents extracted)")
            with col2:
                if st.button("Resume Session", type="primary"):
                    if load_session_from_file():
                        st.rerun()
    
    # Transcript input area
    st.markdown("### 📝 Conversation Transcript")
    
    transcript = st.text_area(
        "Paste your conversation transcript here",
        value=get_session_value("transcript", ""),
        height=350,
        placeholder="Paste a conversation transcript in format:\n[HH:MM:SS] Agent: ...\n[HH:MM:SS] Customer: ...",
        label_visibility="collapsed"
    )
    
    # Use sample transcript button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("📋 Use Sample Transcript", use_container_width=True):
            set_session_value("transcript", SAMPLE_TRANSCRIPT)
            st.rerun()
    
    st.markdown("---")
    
    # Analyze button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        analyze_button = st.button(
            "🔍 Analyze Transcript",
            type="primary",
            use_container_width=True,
            disabled=not transcript.strip()
        )
    
    # Handle analysis
    if analyze_button and transcript.strip():
        set_session_value("transcript", transcript)
        set_session_value("error_message", None)
        
        with st.spinner("Analyzing transcript and extracting intents..."):
            try:
                result = extract_intents(transcript)

                if result.intents:
                    call_log_id = get_session_value("call_log_id_for_save")
                    if call_log_id:
                        init_db()
                        insert_extraction_and_intents(
                            call_log_id,
                            result.intents,
                            result.extraction_timestamp,
                        )
                        set_session_value("call_log_id_for_save", None)
                    set_session_value("intents", result.intents)
                    set_session_value("current_page", "intent_selection")
                    st.rerun()
                else:
                    st.error("No intents could be extracted from this transcript. "
                            "Try a transcript with clearer customer interactions.")
                    
            except ValueError as e:
                st.error(f"Analysis failed: {str(e)}")
            except Exception as e:
                st.error(f"An unexpected error occurred: {str(e)}")


def intent_selection_page() -> None:
    """Render the intent selection page."""
    render_app_header()
    render_page_header(
        title="Choose what to automate",
        subtitle="Select one intent to build your first bot flow. You can add more later."
    )
    
    # Get intents from session
    intents = get_session_value("intents", [])
    selected_index = get_session_value("selected_intent_index")
    
    if not intents:
        render_empty_state(
            title="No intents available",
            message="Go back and analyze a transcript first.",
            icon="📭"
        )
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("← Back to Transcript", use_container_width=True):
                set_session_value("current_page", "transcript_input")
                st.rerun()
        return
    
    # Show demo mode banner
    if is_mock_mode():
        render_info_banner(
            "Demo mode: Showing sample intents. Connect OpenAI API key for live extraction.",
            "💡"
        )
    
    # Summary metrics
    st.markdown(f"**{len(intents)} intents extracted** from your conversation transcript.")
    st.markdown("---")
    
    # Intent cards grid
    # Use columns for grid layout on larger screens
    cols_per_row = 2
    
    for i in range(0, len(intents), cols_per_row):
        cols = st.columns(cols_per_row)
        
        for j, col in enumerate(cols):
            idx = i + j
            if idx < len(intents):
                intent = intents[idx]
                is_selected = selected_index == idx
                
                with col:
                    # Show expanded steps only for selected card
                    clicked = render_intent_card(
                        intent=intent,
                        index=idx,
                        is_selected=is_selected,
                        show_steps=is_selected
                    )
                    
                    if clicked:
                        if is_selected:
                            # Deselect if already selected
                            set_session_value("selected_intent_index", None)
                        else:
                            # Select this intent
                            set_session_value("selected_intent_index", idx)
                        st.rerun()
    
    # Action buttons
    st.markdown("---")
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
    
    with col1:
        if st.button("← Back", use_container_width=True):
            set_session_value("current_page", "transcript_input")
            st.rerun()
    
    with col2:
        if st.button("💾 Resume Later", use_container_width=True):
            if save_session_to_file():
                st.success("Session saved! You can resume later.")
            else:
                st.error("Failed to save session.")

    with col3:
        if st.button("📁 Save to library", use_container_width=True):
            transcript = get_session_value("transcript", "")
            if transcript and intents:
                init_db()
                call_log_id = insert_call_log(transcript_text=transcript, source_file="Pasted transcript")
                insert_extraction_and_intents(call_log_id, intents)
                st.success("Saved to call log library.")
            else:
                st.warning("No transcript or intents to save.")

    with col4:
        generate_disabled = selected_index is None
        if st.button(
            "Generate Draft Flow →",
            type="primary",
            disabled=generate_disabled,
            use_container_width=True
        ):
            # Generate flow for selected intent
            selected_intent = intents[selected_index]
            transcript = get_session_value("transcript", "")
            
            with st.spinner("Generating automation flow..."):
                try:
                    flow = generate_flow(selected_intent, transcript)
                    set_session_value("automation_flow", flow)
                    set_session_value("current_page", "flow_display")
                    st.rerun()
                except ValueError as e:
                    st.error(f"Flow generation failed: {str(e)}")
                except Exception as e:
                    st.error(f"An unexpected error occurred: {str(e)}")


def flow_display_page() -> None:
    """Render the flow display page."""
    render_app_header()
    
    flow = get_session_value("automation_flow")
    
    if not flow:
        render_empty_state(
            title="No flow generated",
            message="Go back and select an intent to generate a flow.",
            icon="📭"
        )
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("← Back to Intents", use_container_width=True):
                set_session_value("current_page", "intent_selection")
                st.rerun()
        return
    
    # Success banner
    st.success("🎉 Automation flow generated successfully!")
    
    # Render the flow
    render_flow_display(flow)
    
    # Action buttons
    st.markdown("---")
    col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
    
    with col1:
        if st.button("← Back to Intents", use_container_width=True):
            set_session_value("current_page", "intent_selection")
            st.rerun()
    
    with col2:
        if st.button("💾 Save Flow", use_container_width=True):
            if save_session_to_file():
                st.success("Flow saved!")
            else:
                st.error("Failed to save.")
    
    with col3:
        # Export as JSON
        flow_json = flow.model_dump_json(indent=2)
        st.download_button(
            "📥 Export JSON",
            data=flow_json,
            file_name=f"automation_flow_{flow.intent_name.replace(' ', '_').lower()}.json",
            mime="application/json",
            use_container_width=True
        )
    
    with col4:
        # Generate System Prompt button
        if st.button("📜 Generate System Prompt", type="primary", use_container_width=True):
            intents = get_session_value("intents", [])
            selected_index = get_session_value("selected_intent_index")
            
            if intents and selected_index is not None:
                selected_intent = intents[selected_index]
                
                with st.spinner("Generating production-ready system prompt..."):
                    try:
                        system_prompt_output = generate_system_prompt(selected_intent, flow)
                        set_session_value("system_prompt_output", system_prompt_output)
                        set_session_value("current_page", "system_prompt_display")
                        st.rerun()
                    except ValueError as e:
                        st.error(f"System prompt generation failed: {str(e)}")
                    except Exception as e:
                        st.error(f"An unexpected error occurred: {str(e)}")
            else:
                st.error("Unable to find selected intent. Please go back and select an intent.")
    
    with col5:
        if st.button("🔄 New Analysis", use_container_width=True):
            # Clear session and start over
            set_session_value("transcript", None)
            set_session_value("intents", None)
            set_session_value("selected_intent_index", None)
            set_session_value("automation_flow", None)
            set_session_value("system_prompt_output", None)
            set_session_value("current_page", "transcript_input")
            st.rerun()


def system_prompt_display_page() -> None:
    """Render the system prompt display page."""
    render_app_header()
    render_page_header(
        title="Production System Prompt",
        subtitle="Deploy-ready system prompt for your chatbot automation."
    )
    
    # Get system prompt output from session
    system_prompt_output = get_session_value("system_prompt_output")
    
    if not system_prompt_output:
        render_empty_state(
            title="No system prompt generated",
            message="Go back and generate a system prompt from the automation flow.",
            icon="📭"
        )
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("← Back to Flow", use_container_width=True):
                set_session_value("current_page", "flow_display")
                st.rerun()
        return
    
    # Show demo mode banner if applicable
    if is_mock_mode():
        render_info_banner(
            "Demo mode: Showing sample system prompt. Connect OpenAI API key for live generation.",
            "💡"
        )
    
    # Success banner
    st.success("🎉 System prompt generated successfully!")
    
    # Get intent complexity for risk assessment
    intents = get_session_value("intents", [])
    selected_index = get_session_value("selected_intent_index")
    intent_complexity = "Simple"
    if intents and selected_index is not None:
        intent_complexity = intents[selected_index].complexity
    
    # Validate the system prompt
    validation = validate_system_prompt_safety(system_prompt_output)
    
    # Show validation results
    st.markdown("### 🛡️ Safety Validation")
    render_validation_results(validation)
    
    # Risk warning for advanced complexity
    if intent_complexity == "Advanced":
        st.warning("⚠️ **Advanced Complexity Intent**: This automation has higher risk of edge cases. "
                  "Consider additional human oversight and thorough testing before deployment.")
    
    st.markdown("---")
    
    # Render the system prompt display
    render_system_prompt_display(system_prompt_output)
    
    st.markdown("---")
    
    # Deployment buttons
    button_actions = render_deployment_buttons()
    
    # Handle button actions
    if button_actions.get("download"):
        # Prepare JSON for download
        output_data = {
            "intent_name": system_prompt_output.intent_name,
            "automation_confidence": system_prompt_output.automation_confidence,
            "system_prompt": system_prompt_output.system_prompt,
            "state_schema": system_prompt_output.state_schema,
            "example_conversation": [
                {"role": msg.role, "content": msg.content}
                for msg in system_prompt_output.example_conversation
            ],
            "validation": validation,
        }
        
        # Show download button with data
        st.download_button(
            "📥 Download System Prompt Package",
            data=json.dumps(output_data, indent=2),
            file_name=f"system_prompt_{system_prompt_output.intent_name.replace(' ', '_').lower()}.json",
            mime="application/json",
            use_container_width=True,
            key="download_system_prompt_json"
        )
    
    if button_actions.get("copy"):
        st.code(system_prompt_output.system_prompt, language="markdown")
        st.info("📋 Use the copy button in the code block above to copy the system prompt.")
    
    st.markdown("---")
    
    # Navigation buttons
    st.markdown("### Navigation")
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
    
    with col1:
        if st.button("← Back to Flow", use_container_width=True):
            set_session_value("current_page", "flow_display")
            st.rerun()
    
    with col2:
        if st.button("← Back to Intents", use_container_width=True):
            set_session_value("current_page", "intent_selection")
            st.rerun()
    
    with col3:
        if st.button("💾 Save All", use_container_width=True):
            if save_session_to_file():
                st.success("All data saved!")
            else:
                st.error("Failed to save.")
    
    with col4:
        if st.button("🔄 New Analysis", type="primary", use_container_width=True):
            # Clear session and start over
            set_session_value("transcript", None)
            set_session_value("intents", None)
            set_session_value("selected_intent_index", None)
            set_session_value("automation_flow", None)
            set_session_value("system_prompt_output", None)
            set_session_value("current_page", "transcript_input")
            st.rerun()


def call_logs_page() -> None:
    """Render the call logs library page."""
    render_app_header()
    render_page_header(
        title="Call Logs Library",
        subtitle="View, analyze, or delete stored call logs."
    )
    init_db()
    logs = list_call_logs(limit=100)
    if not logs:
        render_empty_state(
            title="No call logs yet",
            message="Upload transcript files from the Upload Call Logs page.",
            icon="📁"
        )
        return

    for log in logs:
        preview = (log["transcript_text"] or "")[:200]
        if len(log["transcript_text"] or "") > 200:
            preview += "..."
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.markdown(f"**{log['source_file']}**")
                st.caption(log["created_at"])
                st.text(preview)
            with col2:
                if st.button("View", key=f"view_{log['id']}", use_container_width=True):
                    set_session_value("call_log_view_id", log["id"])
                    set_session_value("current_page", "call_log_view")
                    st.rerun()
                if st.button("Analyze", key=f"analyze_{log['id']}", use_container_width=True):
                    set_session_value("transcript", log["transcript_text"])
                    set_session_value("call_log_id_for_save", log["id"])
                    with st.spinner("Extracting intents..."):
                        try:
                            result = extract_intents(log["transcript_text"])
                            if result.intents:
                                init_db()
                                insert_extraction_and_intents(
                                    log["id"],
                                    result.intents,
                                    result.extraction_timestamp,
                                )
                                set_session_value("intents", result.intents)
                                set_session_value("selected_intent_index", None)
                                set_session_value("current_page", "intent_selection")
                            else:
                                st.warning("No intents found. Try a transcript with clearer customer interactions.")
                                set_session_value("current_page", "transcript_input")
                        except ValueError as e:
                            st.error(str(e))
                            set_session_value("current_page", "transcript_input")
                        except Exception as e:
                            st.error(f"Analysis failed: {str(e)}")
                            set_session_value("current_page", "transcript_input")
                    st.rerun()
            with col3:
                if st.button("Delete", key=f"del_{log['id']}", use_container_width=True):
                    delete_call_log(log["id"])
                    st.rerun()
            st.markdown("---")


def call_log_view_page() -> None:
    """View a single call log and its past extractions."""
    render_app_header()
    log_id = get_session_value("call_log_view_id")
    if not log_id:
        set_session_value("current_page", "call_logs")
        st.rerun()
        return
    log = get_call_log(log_id)
    if not log:
        st.warning("Call log not found.")
        set_session_value("current_page", "call_logs")
        st.rerun()
        return
    render_page_header(title=log["source_file"], subtitle=f"Added {log['created_at']}")
    st.text_area("Transcript", value=log["transcript_text"], height=300, disabled=True, label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**Past analyses**")
    extractions = list_extractions_for_call_log(log_id)
    if not extractions:
        st.caption("No intent extractions yet. Use Analyze from the library to run extraction.")
    else:
        for ext in extractions:
            st.caption(ext["extraction_timestamp"])
            for i in ext["intents"]:
                st.markdown(f"- **{i['name']}** ({i['complexity']}, score {i['feasibility_score']})")
    st.markdown("---")
    if st.button("← Back to Library"):
        set_session_value("call_log_view_id", None)
        set_session_value("current_page", "call_logs")
        st.rerun()


def aggregate_intents_page() -> None:
    """Render aggregated intent analytics."""
    import pandas as pd

    render_app_header()
    render_page_header(
        title="Intent Analytics",
        subtitle="Most common intents across all analyzed call logs."
    )
    init_db()

    col1, col2 = st.columns(2)
    with col1:
        date_from = st.date_input("From date", value=None, key="analytics_from")
    with col2:
        date_to = st.date_input("To date", value=None, key="analytics_to")
    date_from_str = date_from.isoformat() if date_from else None
    date_to_str = date_to.isoformat() if date_to else None

    counts = get_aggregate_intent_counts(limit=30, date_from=date_from_str, date_to=date_to_str)
    if not counts:
        render_empty_state(
            title="No intent data yet",
            message="Analyze some call logs from the library to see aggregated intents.",
            icon="📊"
        )
        return
    df = pd.DataFrame(counts)
    st.bar_chart(df.set_index("name"))
    st.markdown("---")
    st.markdown("**Top intents**")
    for row in counts:
        st.markdown(f"- **{row['name']}**: {row['count']} occurrence(s)")

    st.markdown("---")
    st.markdown("**Intent trends over time**")
    trends = get_intent_trends(group_by="day", date_from=date_from_str, date_to=date_to_str, limit=50)
    if trends:
        trends_df = pd.DataFrame(trends)
        st.dataframe(trends_df, use_container_width=True, hide_index=True)
    else:
        st.caption("No time-series data yet.")
