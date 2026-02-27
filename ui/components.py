"""Reusable UI components for the Bot Builder application."""

import html
from typing import Callable, Optional, List
import streamlit as st

from models.intent_models import Intent, AutomationFlow
from ui.styles import get_complexity_badge_html, get_feasibility_badge_html


def render_app_header() -> None:
    """Render the application header with title and AI badge."""
    header_html = """
    <div class="app-header">
        <h1 class="app-title">
            🤖 Bot Builder
            <span class="ai-badge">AI-First</span>
        </h1>
    </div>
    """
    st.html(header_html)


def render_page_header(title: str, subtitle: str) -> None:
    """Render a page header with title and subtitle.
    
    Args:
        title: The main page title.
        subtitle: The subtitle text.
    """
    # Escape text content
    title_escaped = html.escape(title)
    subtitle_escaped = html.escape(subtitle)
    
    header_html = f"""
    <div class="page-header">
        <h2 class="page-title">{title_escaped}</h2>
        <p class="page-subtitle">{subtitle_escaped}</p>
    </div>
    """
    st.html(header_html)


def render_info_banner(message: str, icon: str = "💡") -> None:
    """Render an info banner.
    
    Args:
        message: The message to display.
        icon: The icon to show.
    """
    # Escape text content
    message_escaped = html.escape(message)
    
    banner_html = f"""
    <div class="info-banner">
        <span class="info-banner-icon">{icon}</span>
        <span class="info-banner-text">{message_escaped}</span>
    </div>
    """
    st.html(banner_html)


def render_complexity_badge(complexity: str) -> None:
    """Render a complexity badge.
    
    Args:
        complexity: The complexity level (Simple, Medium, Advanced).
    """
    st.html(get_complexity_badge_html(complexity))


def render_feasibility_badge(score: int) -> None:
    """Render a feasibility score badge.
    
    Args:
        score: The feasibility score (0-100).
    """
    st.html(get_feasibility_badge_html(score))


def render_sample_chips(queries: List[str]) -> None:
    """Render sample query chips.
    
    Args:
        queries: List of sample queries to display.
    """
    chips_html = '<div class="sample-chips">'
    for query in queries[:3]:  # Limit to 3 chips
        query_escaped = html.escape(query)
        chips_html += f'''
        <span class="sample-chip">
            <span class="sample-chip-icon">💬</span>
            {query_escaped}
        </span>
        '''
    chips_html += '</div>'
    st.html(chips_html)


def render_step_list(steps: List[str], title: str = "High-Level Steps") -> None:
    """Render a numbered list of steps.
    
    Args:
        steps: List of step descriptions.
        title: Title for the section.
    """
    title_escaped = html.escape(title)
    step_html = f'''
    <div class="expandable-section">
        <div class="section-title">📋 {title_escaped}</div>
        <ul class="step-list">
    '''
    for i, step in enumerate(steps, 1):
        step_escaped = html.escape(step)
        step_html += f'''
        <li class="step-item">
            <span class="step-number">{i}</span>
            <span>{step_escaped}</span>
        </li>
        '''
    step_html += '</ul></div>'
    st.html(step_html)


def render_intent_card(
    intent: Intent,
    index: int,
    is_selected: bool = False,
    show_steps: bool = False
) -> bool:
    """Render an intent card.
    
    Args:
        intent: The Intent object to display.
        index: The index of this intent in the list.
        is_selected: Whether this card is currently selected.
        show_steps: Whether to show the expandable steps section.
        
    Returns:
        True if this card was clicked/selected.
    """
    selected_class = "selected" if is_selected else ""
    
    # Build badge HTML
    complexity_badge = get_complexity_badge_html(intent.complexity)
    feasibility_badge = get_feasibility_badge_html(intent.feasibility_score)
    
    # Escape text content to prevent HTML injection
    intent_name_escaped = html.escape(intent.name)
    intent_description_escaped = html.escape(intent.description)
    
    # Build sample chips HTML with escaped content
    chips_html = '<div class="sample-chips">'
    for query in intent.sample_queries[:3]:
        query_escaped = html.escape(query)
        chips_html += f'''
        <span class="sample-chip">
            <span class="sample-chip-icon">💬</span>
            {query_escaped}
        </span>
        '''
    chips_html += '</div>'
    
    # Build steps HTML if needed with escaped content
    steps_html = ""
    if show_steps:
        steps_html = '''
        <div class="expandable-section">
            <div class="section-title">📋 High-Level Steps</div>
            <ul class="step-list">
        '''
        for i, step in enumerate(intent.high_level_steps, 1):
            step_escaped = html.escape(step)
            steps_html += f'''
            <li class="step-item">
                <span class="step-number">{i}</span>
                <span>{step_escaped}</span>
            </li>
            '''
        steps_html += '</ul></div>'
    
    # Full card HTML
    card_html = f'''
    <div class="intent-card {selected_class}">
        <div class="intent-card-header">
            <h3 class="intent-name">{intent_name_escaped}</h3>
            <div style="display: flex; gap: 0.5rem; flex-wrap: wrap;">
                {complexity_badge}
                {feasibility_badge}
            </div>
        </div>
        <p class="intent-description">{intent_description_escaped}</p>
        {chips_html}
        {steps_html}
    </div>
    '''
    
    st.html(card_html)
    
    # Button for selection
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        button_label = "✓ Selected" if is_selected else "Select this intent"
        button_type = "primary" if is_selected else "secondary"
        clicked = st.button(
            button_label,
            key=f"select_intent_{index}",
            type=button_type,
            use_container_width=True
        )
    
    return clicked


def render_flow_display(flow: AutomationFlow) -> None:
    """Render the automation flow display.
    
    Args:
        flow: The AutomationFlow to display.
    """
    intent_name_escaped = html.escape(flow.intent_name)
    st.markdown(f"## 🔄 Automation Flow: {intent_name_escaped}")
    
    # Trigger Conditions
    with st.expander("⚡ Trigger Conditions", expanded=True):
        trigger_html = '<ul class="flow-list">'
        for condition in flow.trigger_conditions:
            condition_escaped = html.escape(condition)
            trigger_html += f'<li class="flow-list-item">{condition_escaped}</li>'
        trigger_html += '</ul>'
        st.html(trigger_html)
    
    # Required Entities
    with st.expander("📦 Required Entities", expanded=True):
        entity_html = '<ul class="flow-list">'
        for entity in flow.entities_required:
            entity_escaped = html.escape(entity)
            entity_html += f'<li class="flow-list-item">{entity_escaped}</li>'
        entity_html += '</ul>'
        st.html(entity_html)
    
    # Automation Steps
    with st.expander("📋 Automation Steps", expanded=True):
        steps_html = '<ul class="step-list">'
        for i, step in enumerate(flow.steps, 1):
            step_escaped = html.escape(step)
            steps_html += f'''
            <li class="step-item">
                <span class="step-number">{i}</span>
                <span>{step_escaped}</span>
            </li>
            '''
        steps_html += '</ul>'
        st.html(steps_html)
    
    # Decision Points
    with st.expander("🔀 Decision Points", expanded=True):
        decision_html = '<ul class="flow-list">'
        for decision in flow.decision_points:
            decision_escaped = html.escape(decision)
            decision_html += f'<li class="flow-list-item">{decision_escaped}</li>'
        decision_html += '</ul>'
        st.html(decision_html)
    
    # API Integrations
    if flow.api_integrations:
        with st.expander("🔌 API Integrations", expanded=True):
            api_html = '<ul class="flow-list">'
            for api in flow.api_integrations:
                api_escaped = html.escape(api)
                api_html += f'<li class="flow-list-item">{api_escaped}</li>'
            api_html += '</ul>'
            st.html(api_html)
    
    # Fallback Logic
    with st.expander("🔄 Fallback Logic", expanded=True):
        fallback_escaped = html.escape(flow.fallback_logic)
        st.html(f'<div class="flow-text">{fallback_escaped}</div>')
    
    # Escalation Logic
    with st.expander("🚨 Escalation Logic", expanded=True):
        escalation_escaped = html.escape(flow.escalation_logic)
        st.html(f'<div class="flow-text">{escalation_escaped}</div>')


def render_loading_skeleton(count: int = 3) -> None:
    """Render loading skeleton cards.
    
    Args:
        count: Number of skeleton cards to show.
    """
    for _ in range(count):
        skeleton_html = '''
        <div class="intent-card">
            <div class="skeleton skeleton-text" style="width: 60%; height: 1.5rem;"></div>
            <div class="skeleton skeleton-text" style="width: 100%; margin-top: 1rem;"></div>
            <div class="skeleton skeleton-text" style="width: 80%;"></div>
            <div style="display: flex; gap: 0.5rem; margin-top: 1rem;">
                <div class="skeleton" style="width: 100px; height: 2rem; border-radius: 20px;"></div>
                <div class="skeleton" style="width: 120px; height: 2rem; border-radius: 20px;"></div>
            </div>
        </div>
        '''
        st.html(skeleton_html)


def render_empty_state(
    title: str = "No intents found",
    message: str = "Try analyzing a conversation transcript to extract intents.",
    icon: str = "📭"
) -> None:
    """Render an empty state message.
    
    Args:
        title: The main title text.
        message: The descriptive message.
        icon: The icon to display.
    """
    # Escape text content
    title_escaped = html.escape(title)
    message_escaped = html.escape(message)
    
    empty_html = f'''
    <div class="empty-state">
        <div class="empty-state-icon">{icon}</div>
        <div class="empty-state-title">{title_escaped}</div>
        <div class="empty-state-text">{message_escaped}</div>
    </div>
    '''
    st.html(empty_html)


def render_confidence_indicator(confidence: int, intent_complexity: str = "Simple") -> None:
    """Render confidence indicator with warnings.
    
    Args:
        confidence: Automation confidence score (0-100).
        intent_complexity: Complexity level for additional risk assessment.
    """
    # Determine color and label
    if confidence >= 80:
        color = "#22c55e"  # green
        label = "High Confidence"
        icon = "✅"
    elif confidence >= 60:
        color = "#eab308"  # yellow
        label = "Medium Confidence"
        icon = "⚠️"
    else:
        color = "#ef4444"  # red
        label = "Low Confidence"
        icon = "🚨"
    
    # Build warning messages
    warnings = []
    if confidence < 60:
        warnings.append("Automation confidence below threshold. Human oversight strongly recommended.")
    if intent_complexity == "Advanced":
        warnings.append("Advanced complexity intent - higher risk of edge cases.")
    
    indicator_html = f'''
    <div class="confidence-indicator">
        <div class="confidence-bar-container">
            <div class="confidence-bar" style="width: {confidence}%; background: {color};"></div>
        </div>
        <div class="confidence-label">
            <span>{icon}</span>
            <span style="color: {color}; font-weight: 600;">{confidence}% - {label}</span>
        </div>
    </div>
    '''
    st.html(indicator_html)
    
    # Show warnings
    for warning in warnings:
        st.warning(warning)


def render_system_prompt_display(system_prompt_output) -> None:
    """Render the complete system prompt display with all sections.
    
    Args:
        system_prompt_output: SystemPromptOutput object to display.
    """
    from models.intent_models import SystemPromptOutput
    
    # Header with intent name (escaped)
    intent_name_escaped = html.escape(system_prompt_output.intent_name)
    st.markdown(f"## 📜 System Prompt: {intent_name_escaped}")
    
    # Confidence indicator
    st.markdown("### Automation Confidence")
    render_confidence_indicator(system_prompt_output.automation_confidence)
    
    st.markdown("---")
    
    # System Prompt Section (copyable)
    with st.expander("📝 System Prompt (Deployable)", expanded=True):
        st.html("""
        <div class="copy-hint">Click the copy icon in the top-right to copy the prompt</div>
        """)
        st.code(system_prompt_output.system_prompt, language="markdown")
    
    # State Schema Section
    with st.expander("🗂️ State Schema", expanded=True):
        st.markdown("**Conversation state variables for slot-filling and tracking:**")
        
        # Render as formatted table
        schema_html = '<div class="state-schema-container">'
        for var_name, var_config in system_prompt_output.state_schema.items():
            var_type = var_config.get("type", "string")
            required = var_config.get("required", False)
            default = var_config.get("default", None)
            
            # Escape all text content
            var_name_escaped = html.escape(str(var_name))
            var_type_escaped = html.escape(str(var_type))
            default_escaped = html.escape(str(default)) if default is not None else ''
            
            required_badge = '<span class="badge-required">REQUIRED</span>' if required else '<span class="badge-optional">optional</span>'
            default_text = f'<span class="default-value">default: {default_escaped}</span>' if default is not None else ''
            
            schema_html += f'''
            <div class="state-variable">
                <code class="var-name">{var_name_escaped}</code>
                <span class="var-type">{var_type_escaped}</span>
                {required_badge}
                {default_text}
            </div>
            '''
        schema_html += '</div>'
        st.html(schema_html)
        
        # Also show raw JSON
        st.markdown("**Raw JSON Schema:**")
        st.json(system_prompt_output.state_schema)
    
    # Example Conversation Section
    with st.expander("💬 Example Conversation", expanded=True):
        st.markdown("**Demonstration of expected bot behavior:**")
        
        for msg in system_prompt_output.example_conversation:
            if msg.role == "user":
                render_chat_message(msg.content, is_user=True)
            else:
                render_chat_message(msg.content, is_user=False)


def render_chat_message(content: str, is_user: bool = True) -> None:
    """Render a chat message bubble.
    
    Args:
        content: The message content.
        is_user: Whether this is a user message (True) or assistant message (False).
    """
    role_class = "user-message" if is_user else "assistant-message"
    role_label = "User" if is_user else "Bot"
    role_icon = "👤" if is_user else "🤖"
    
    # Escape content and convert newlines to <br> for HTML display
    content_escaped = html.escape(content).replace('\n', '<br>')
    
    msg_html = f'''
    <div class="chat-message {role_class}">
        <div class="chat-header">
            <span class="chat-icon">{role_icon}</span>
            <span class="chat-role">{role_label}</span>
        </div>
        <div class="chat-content">{content_escaped}</div>
    </div>
    '''
    st.html(msg_html)


def render_validation_results(validation: dict) -> None:
    """Render system prompt validation results.
    
    Args:
        validation: Dictionary with validation results from validate_system_prompt_safety.
    """
    # Overall status
    if validation["is_production_ready"]:
        st.success("✅ System prompt is production-ready!")
    elif validation["is_valid"]:
        st.warning("⚠️ System prompt is valid but has warnings. Review before deployment.")
    else:
        st.error("❌ System prompt has errors that must be fixed before deployment.")
    
    # Show errors
    if validation["errors"]:
        st.markdown("**Errors:**")
        for error in validation["errors"]:
            st.error(f"• {error}")
    
    # Show warnings
    if validation["warnings"]:
        st.markdown("**Warnings:**")
        for warning in validation["warnings"]:
            st.warning(f"• {warning}")


def render_deployment_buttons() -> dict:
    """Render deployment action buttons.
    
    Returns:
        Dictionary indicating which buttons were clicked.
    """
    st.markdown("### 🚀 Deployment Options")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        download_clicked = st.button("📥 Download JSON", use_container_width=True)
    
    with col2:
        copy_clicked = st.button("📋 Copy to Clipboard", use_container_width=True)
    
    with col3:
        st.button(
            "🔗 Deploy to LangGraph",
            use_container_width=True,
            disabled=True,
            help="Coming soon: Direct deployment to LangGraph"
        )
    
    # Additional deployment options (placeholders)
    st.markdown("---")
    st.markdown("**Coming Soon:**")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.button("💬 Deploy to Slack", disabled=True, use_container_width=True)
    with col2:
        st.button("📱 Deploy to WhatsApp", disabled=True, use_container_width=True)
    with col3:
        st.button("🌐 Deploy to Web Widget", disabled=True, use_container_width=True)
    with col4:
        st.button("📧 Deploy to Email", disabled=True, use_container_width=True)
    
    return {
        "download": download_clicked,
        "copy": copy_clicked
    }
