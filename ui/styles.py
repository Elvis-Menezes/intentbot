"""Custom CSS styles for the Bot Builder application."""

import streamlit as st


def inject_custom_css() -> None:
    """Inject custom CSS styles into the Streamlit app."""
    
    css = """
    <style>
    /* ============================================
       GLOBAL STYLES
       ============================================ */
    
    .main {
        padding-top: 1rem;
    }
    
    /* Header styling */
    .app-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 1rem 0;
        border-bottom: 1px solid #e0e0e0;
        margin-bottom: 2rem;
    }
    
    .app-title {
        font-size: 1.8rem;
        font-weight: 700;
        color: #1a1a2e;
        margin: 0;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    
    .ai-badge {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Page header */
    .page-header {
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .page-title {
        font-size: 2rem;
        font-weight: 700;
        color: #1a1a2e;
        margin-bottom: 0.5rem;
    }
    
    .page-subtitle {
        font-size: 1.1rem;
        color: #666;
        margin: 0;
    }
    
    /* ============================================
       INTENT CARD STYLES
       ============================================ */
    
    .intent-card {
        background: white;
        border: 2px solid #e8e8e8;
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
        cursor: pointer;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    }
    
    .intent-card:hover {
        border-color: #667eea;
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.15);
        transform: translateY(-2px);
    }
    
    .intent-card.selected {
        border-color: #667eea;
        border-width: 3px;
        background: linear-gradient(180deg, #f8f9ff 0%, #ffffff 100%);
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.2);
    }
    
    .intent-card-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 1rem;
    }
    
    .intent-name {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1a1a2e;
        margin: 0;
    }
    
    .intent-description {
        color: #555;
        font-size: 0.95rem;
        line-height: 1.5;
        margin-bottom: 1rem;
    }
    
    /* ============================================
       BADGE STYLES
       ============================================ */
    
    .complexity-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.35rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .badge-simple {
        background: #dcfce7;
        color: #166534;
    }
    
    .badge-medium {
        background: #fef3c7;
        color: #92400e;
    }
    
    .badge-advanced {
        background: #fee2e2;
        color: #991b1b;
    }
    
    .feasibility-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.35rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        background: #e0e7ff;
        color: #3730a3;
    }
    
    /* ============================================
       CHIP / PILL STYLES
       ============================================ */
    
    .sample-chips {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin: 1rem 0;
    }
    
    .sample-chip {
        background: #f3f4f6;
        color: #374151;
        padding: 0.5rem 0.875rem;
        border-radius: 20px;
        font-size: 0.85rem;
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        transition: background 0.2s ease;
    }
    
    .sample-chip:hover {
        background: #e5e7eb;
    }
    
    .sample-chip-icon {
        color: #667eea;
        font-size: 0.9rem;
    }
    
    /* ============================================
       METRICS STYLES
       ============================================ */
    
    .metrics-row {
        display: flex;
        gap: 1.5rem;
        margin-bottom: 1rem;
    }
    
    .metric-item {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        color: #666;
        font-size: 0.9rem;
    }
    
    .metric-value {
        font-weight: 600;
        color: #333;
    }
    
    /* ============================================
       EXPANDABLE SECTION STYLES
       ============================================ */
    
    .expandable-section {
        margin-top: 1rem;
        padding-top: 1rem;
        border-top: 1px solid #e8e8e8;
    }
    
    .section-title {
        font-size: 0.9rem;
        font-weight: 600;
        color: #333;
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .step-list {
        list-style: none;
        padding: 0;
        margin: 0;
    }
    
    .step-item {
        display: flex;
        align-items: flex-start;
        gap: 0.75rem;
        padding: 0.5rem 0;
        font-size: 0.9rem;
        color: #555;
    }
    
    .step-number {
        background: #667eea;
        color: white;
        width: 22px;
        height: 22px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.75rem;
        font-weight: 600;
        flex-shrink: 0;
    }
    
    /* ============================================
       FLOW DISPLAY STYLES
       ============================================ */
    
    .flow-section {
        background: white;
        border: 1px solid #e8e8e8;
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
    }
    
    .flow-section-title {
        font-size: 1rem;
        font-weight: 600;
        color: #1a1a2e;
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .flow-section-icon {
        font-size: 1.1rem;
    }
    
    .flow-list {
        list-style: none;
        padding: 0;
        margin: 0;
    }
    
    .flow-list-item {
        padding: 0.4rem 0;
        padding-left: 1.5rem;
        position: relative;
        color: #555;
        font-size: 0.95rem;
    }
    
    .flow-list-item::before {
        content: "→";
        position: absolute;
        left: 0;
        color: #667eea;
    }
    
    .flow-text {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 1rem;
        color: #555;
        font-size: 0.95rem;
        line-height: 1.6;
    }
    
    /* ============================================
       BUTTON STYLES
       ============================================ */
    
    .btn-row {
        display: flex;
        justify-content: center;
        gap: 1rem;
        margin-top: 2rem;
        padding-top: 1.5rem;
        border-top: 1px solid #e8e8e8;
    }
    
    /* Override Streamlit button styles */
    .stButton > button {
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
    
    /* Primary button */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
    }
    
    /* ============================================
       LOADING SKELETON STYLES
       ============================================ */
    
    @keyframes shimmer {
        0% {
            background-position: -200% 0;
        }
        100% {
            background-position: 200% 0;
        }
    }
    
    .skeleton {
        background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
        background-size: 200% 100%;
        animation: shimmer 1.5s infinite;
        border-radius: 8px;
    }
    
    .skeleton-card {
        height: 200px;
        margin-bottom: 1rem;
    }
    
    .skeleton-text {
        height: 1rem;
        margin-bottom: 0.5rem;
    }
    
    .skeleton-text.short {
        width: 60%;
    }
    
    /* ============================================
       INFO BANNER STYLES
       ============================================ */
    
    .info-banner {
        background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%);
        border: 1px solid #a5b4fc;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    
    .info-banner-icon {
        font-size: 1.5rem;
    }
    
    .info-banner-text {
        color: #3730a3;
        font-size: 0.95rem;
    }
    
    /* ============================================
       TRANSCRIPT INPUT STYLES
       ============================================ */
    
    .transcript-container {
        background: white;
        border: 2px solid #e8e8e8;
        border-radius: 16px;
        padding: 1.5rem;
    }
    
    .stTextArea textarea {
        border-radius: 12px;
        border: 1px solid #e8e8e8;
        font-family: 'Monaco', 'Menlo', monospace;
        font-size: 0.9rem;
        line-height: 1.6;
    }
    
    .stTextArea textarea:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* ============================================
       EMPTY STATE STYLES
       ============================================ */
    
    .empty-state {
        text-align: center;
        padding: 3rem 2rem;
        color: #666;
    }
    
    .empty-state-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
        opacity: 0.5;
    }
    
    .empty-state-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #333;
        margin-bottom: 0.5rem;
    }
    
    .empty-state-text {
        font-size: 1rem;
        color: #666;
    }
    
    /* ============================================
       RESPONSIVE ADJUSTMENTS
       ============================================ */
    
    @media (max-width: 768px) {
        .intent-card {
            padding: 1rem;
        }
        
        .page-title {
            font-size: 1.5rem;
        }
        
        .sample-chips {
            flex-direction: column;
        }
        
        .metrics-row {
            flex-direction: column;
            gap: 0.5rem;
        }
        
        .btn-row {
            flex-direction: column;
        }
    }
    
    /* ============================================
       SYSTEM PROMPT STYLES
       ============================================ */
    
    .confidence-indicator {
        margin: 1rem 0;
    }
    
    .confidence-bar-container {
        height: 12px;
        background: #e5e7eb;
        border-radius: 6px;
        overflow: hidden;
        margin-bottom: 0.5rem;
    }
    
    .confidence-bar {
        height: 100%;
        border-radius: 6px;
        transition: width 0.5s ease;
    }
    
    .confidence-label {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.95rem;
    }
    
    .state-schema-container {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .state-variable {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.5rem 0;
        border-bottom: 1px solid #e2e8f0;
    }
    
    .state-variable:last-child {
        border-bottom: none;
    }
    
    .var-name {
        font-family: monospace;
        background: #1e293b;
        color: #e2e8f0;
        padding: 0.25rem 0.5rem;
        border-radius: 4px;
        font-size: 0.85rem;
    }
    
    .var-type {
        color: #6366f1;
        font-size: 0.85rem;
        font-weight: 500;
    }
    
    .badge-required {
        background: #fef2f2;
        color: #dc2626;
        padding: 0.15rem 0.5rem;
        border-radius: 10px;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
    }
    
    .badge-optional {
        background: #f0fdf4;
        color: #16a34a;
        padding: 0.15rem 0.5rem;
        border-radius: 10px;
        font-size: 0.7rem;
        font-weight: 600;
    }
    
    .default-value {
        color: #9ca3af;
        font-size: 0.8rem;
        font-style: italic;
    }
    
    .copy-hint {
        color: #6b7280;
        font-size: 0.85rem;
        margin-bottom: 0.5rem;
        font-style: italic;
    }
    
    /* Chat message styles */
    .chat-message {
        margin: 0.75rem 0;
        padding: 1rem;
        border-radius: 12px;
        max-width: 85%;
    }
    
    .chat-message.user-message {
        background: #f3f4f6;
        margin-left: auto;
        border-bottom-right-radius: 4px;
    }
    
    .chat-message.assistant-message {
        background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
        border: 1px solid #667eea30;
        margin-right: auto;
        border-bottom-left-radius: 4px;
    }
    
    .chat-header {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.5rem;
    }
    
    .chat-icon {
        font-size: 1rem;
    }
    
    .chat-role {
        font-size: 0.8rem;
        font-weight: 600;
        color: #4b5563;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .chat-content {
        color: #1f2937;
        line-height: 1.5;
        white-space: pre-wrap;
    }
    
    /* ============================================
       UTILITY CLASSES
       ============================================ */
    
    .mt-1 { margin-top: 0.5rem; }
    .mt-2 { margin-top: 1rem; }
    .mt-3 { margin-top: 1.5rem; }
    .mb-1 { margin-bottom: 0.5rem; }
    .mb-2 { margin-bottom: 1rem; }
    .mb-3 { margin-bottom: 1.5rem; }
    .text-center { text-align: center; }
    .text-muted { color: #666; }
    
    </style>
    """
    
    st.markdown(css, unsafe_allow_html=True)


def get_complexity_badge_html(complexity: str) -> str:
    """Generate HTML for a complexity badge.
    
    Args:
        complexity: The complexity level (Simple, Medium, Advanced).
        
    Returns:
        HTML string for the badge.
    """
    badge_class = {
        "Simple": "badge-simple",
        "Medium": "badge-medium",
        "Advanced": "badge-advanced"
    }.get(complexity, "badge-simple")
    
    icon = {
        "Simple": "⚡",
        "Medium": "⚙️",
        "Advanced": "🔧"
    }.get(complexity, "⚡")
    
    return f'<span class="complexity-badge {badge_class}">{icon} {complexity}</span>'


def get_feasibility_badge_html(score: int) -> str:
    """Generate HTML for a feasibility score badge.
    
    Args:
        score: The feasibility score (0-100).
        
    Returns:
        HTML string for the badge.
    """
    return f'<span class="feasibility-badge">🎯 {score}% Automatable</span>'
