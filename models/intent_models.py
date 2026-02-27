"""Pydantic models for intent extraction and automation flow generation."""

from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, field_validator


class Intent(BaseModel):
    """Represents an extracted intent from conversation transcript."""
    
    name: str = Field(
        ...,
        description="Short, descriptive name of the intent",
        min_length=2,
        max_length=100
    )
    description: str = Field(
        ...,
        description="Detailed description of what this intent covers"
    )
    complexity: Literal["Simple", "Medium", "Advanced"] = Field(
        ...,
        description="Complexity level for automation"
    )
    feasibility_score: int = Field(
        ...,
        description="Automation feasibility score from 0-100",
        ge=0,
        le=100
    )
    sample_queries: List[str] = Field(
        ...,
        description="Example user utterances that match this intent",
        min_length=1,
        max_length=5
    )
    high_level_steps: List[str] = Field(
        ...,
        description="High-level steps required to handle this intent",
        min_length=1
    )

    @field_validator("sample_queries")
    @classmethod
    def validate_sample_queries(cls, v: List[str]) -> List[str]:
        """Ensure sample queries are not empty strings."""
        return [q.strip() for q in v if q.strip()]


class IntentExtractionResult(BaseModel):
    """Result of intent extraction from a transcript."""
    
    intents: List[Intent] = Field(
        default_factory=list,
        description="List of extracted intents"
    )
    original_transcript: str = Field(
        ...,
        description="The original transcript that was analyzed"
    )
    extraction_timestamp: datetime = Field(
        default_factory=datetime.now,
        description="When the extraction was performed"
    )
    
    @property
    def intent_count(self) -> int:
        """Return the number of extracted intents."""
        return len(self.intents)
    
    def get_intent_by_name(self, name: str) -> Optional[Intent]:
        """Get an intent by its name."""
        for intent in self.intents:
            if intent.name.lower() == name.lower():
                return intent
        return None


class AutomationFlow(BaseModel):
    """Represents a generated automation flow for an intent."""
    
    intent_name: str = Field(
        ...,
        description="Name of the intent this flow automates"
    )
    trigger_conditions: List[str] = Field(
        ...,
        description="Conditions that trigger this automation flow"
    )
    entities_required: List[str] = Field(
        ...,
        description="Data entities needed to execute this flow"
    )
    steps: List[str] = Field(
        ...,
        description="Sequential steps in the automation flow"
    )
    decision_points: List[str] = Field(
        ...,
        description="Decision branches in the flow"
    )
    api_integrations: List[str] = Field(
        default_factory=list,
        description="External APIs or services needed"
    )
    fallback_logic: str = Field(
        ...,
        description="What to do when automation cannot handle the request"
    )
    escalation_logic: str = Field(
        ...,
        description="When and how to escalate to human agents"
    )
    
    @property
    def step_count(self) -> int:
        """Return the number of steps in the flow."""
        return len(self.steps)
    
    @property
    def has_api_integrations(self) -> bool:
        """Check if flow requires API integrations."""
        return len(self.api_integrations) > 0


class SessionState(BaseModel):
    """Model for persisting session state to file."""
    
    transcript: Optional[str] = Field(
        default=None,
        description="The input transcript"
    )
    intents: Optional[List[Intent]] = Field(
        default=None,
        description="Extracted intents"
    )
    selected_intent_index: Optional[int] = Field(
        default=None,
        description="Index of the selected intent"
    )
    automation_flow: Optional[AutomationFlow] = Field(
        default=None,
        description="Generated automation flow"
    )
    system_prompt_output: Optional["SystemPromptOutput"] = Field(
        default=None,
        description="Generated system prompt for deployment"
    )
    current_page: str = Field(
        default="transcript_input",
        description="Current page in the application"
    )
    saved_at: datetime = Field(
        default_factory=datetime.now,
        description="When the session was saved"
    )
    
    class Config:
        """Pydantic model configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# JSON Schema examples for LLM prompting
INTENT_SCHEMA_EXAMPLE = {
    "intents": [
        {
            "name": "Order Status Inquiry",
            "description": "Customer wants to know the current status of their order",
            "complexity": "Simple",
            "feasibility_score": 85,
            "sample_queries": [
                "Where is my order?",
                "What's the status of order #12345?",
                "When will my package arrive?"
            ],
            "high_level_steps": [
                "Identify customer and order",
                "Fetch order status from system",
                "Provide tracking information",
                "Offer additional assistance"
            ]
        }
    ]
}

FLOW_SCHEMA_EXAMPLE = {
    "intent_name": "Order Status Inquiry",
    "trigger_conditions": [
        "User asks about order status",
        "User mentions order number or tracking",
        "User asks when package will arrive"
    ],
    "entities_required": [
        "order_id",
        "customer_id",
        "email (optional)"
    ],
    "steps": [
        "Greet customer and acknowledge request",
        "Extract order ID from conversation or ask for it",
        "Validate order belongs to customer",
        "Fetch current order status from Order Management System",
        "Format status information in friendly message",
        "Provide tracking link if available",
        "Ask if customer needs anything else"
    ],
    "decision_points": [
        "If order ID not provided: Ask customer for order number",
        "If order not found: Apologize and offer to search by email",
        "If order delayed: Provide explanation and estimated new date",
        "If order delivered: Confirm delivery and ask for feedback"
    ],
    "api_integrations": [
        "Order Management System API",
        "Shipping Carrier Tracking API"
    ],
    "fallback_logic": "If unable to find order after 3 attempts, apologize and offer to connect with human agent for manual lookup",
    "escalation_logic": "Escalate to human agent if: 1) Customer expresses frustration, 2) Order is significantly delayed (>7 days), 3) Multiple failed lookup attempts"
}


class ConversationMessage(BaseModel):
    """A single message in an example conversation."""
    
    role: Literal["user", "assistant"] = Field(
        ...,
        description="Who sent the message"
    )
    content: str = Field(
        ...,
        description="The message content"
    )


class SystemPromptOutput(BaseModel):
    """Output from system prompt generation for chatbot deployment."""
    
    intent_name: str = Field(
        ...,
        description="Name of the intent this system prompt automates"
    )
    automation_confidence: int = Field(
        ...,
        description="Confidence score for full automation (0-100)",
        ge=0,
        le=100
    )
    system_prompt: str = Field(
        ...,
        description="The complete production-ready system prompt"
    )
    state_schema: dict = Field(
        ...,
        description="State variables and their types for conversation tracking"
    )
    example_conversation: List[ConversationMessage] = Field(
        ...,
        description="Example conversation demonstrating the bot behavior",
        min_length=2
    )
    
    @property
    def is_high_confidence(self) -> bool:
        """Check if automation confidence is high enough for deployment."""
        return self.automation_confidence >= 60
    
    @property
    def confidence_level(self) -> str:
        """Return human-readable confidence level."""
        if self.automation_confidence >= 80:
            return "High"
        elif self.automation_confidence >= 60:
            return "Medium"
        else:
            return "Low"


SYSTEM_PROMPT_SCHEMA_EXAMPLE = {
    "intent_name": "Order Status Inquiry",
    "automation_confidence": 85,
    "system_prompt": """You are an AI automation agent responsible ONLY for handling Order Status Inquiry requests.

## IDENTITY & ROLE
- Name: OrderBot
- Domain: E-commerce customer support
- Scope: Order status tracking and delivery information ONLY

## ALLOWED TOPICS
- Order status inquiries
- Tracking information requests
- Delivery date questions
- Package location questions

## DISALLOWED TOPICS
- Refunds or returns (escalate to human)
- Payment issues (escalate to human)
- Product recommendations (politely decline)
- Any topic outside order tracking

## STATE VARIABLES
Track these throughout the conversation:
- order_id: string | null
- customer_verified: boolean
- status_retrieved: boolean
- tracking_provided: boolean

## AUTOMATION FLOW
1. TRIGGER: User mentions order, package, delivery, or tracking
2. COLLECT: Ask for order_id if not provided
3. VALIDATE: Confirm order belongs to customer
4. RETRIEVE: [API_CALL: GET /orders/{order_id}/status]
5. RESPOND: Format status in friendly message
6. CONFIRM: Ask if customer needs anything else

## DECISION RULES
- IF order_id missing → Ask: "Could you please provide your order number?"
- IF order not found → "I couldn't find that order. Could you double-check the number?"
- IF order delayed → Apologize and provide new estimate
- IF order delivered → Confirm delivery details

## ERROR HANDLING
- Max 3 attempts to collect order_id before escalation
- If API fails → "I'm having trouble accessing order information. Let me connect you with a specialist."

## ESCALATION TRIGGERS
- Customer expresses frustration
- Order delayed > 7 days
- Customer explicitly requests human
- Issue outside automation scope

## TONE GUIDELINES
- Professional and concise
- Empathetic when issues arise
- Never invent information
- Always confirm before sensitive actions""",
    "state_schema": {
        "order_id": {"type": "string", "required": True, "collected": False},
        "customer_email": {"type": "string", "required": False, "collected": False},
        "customer_verified": {"type": "boolean", "default": False},
        "status_retrieved": {"type": "boolean", "default": False},
        "tracking_provided": {"type": "boolean", "default": False},
        "escalation_triggered": {"type": "boolean", "default": False},
        "failed_attempts": {"type": "integer", "default": 0}
    },
    "example_conversation": [
        {"role": "user", "content": "Hi, where is my order?"},
        {"role": "assistant", "content": "Hello! I'd be happy to help you track your order. Could you please provide your order number?"},
        {"role": "user", "content": "It's #12345"},
        {"role": "assistant", "content": "Thank you! I found order #12345. It's currently in transit and expected to arrive by Friday, March 3rd. Here's your tracking link: [tracking_url]. Is there anything else I can help you with?"},
        {"role": "user", "content": "No, that's all. Thanks!"},
        {"role": "assistant", "content": "You're welcome! Have a great day!"}
    ]
}
