"""Intent extraction logic using LLM."""

from typing import List
from datetime import datetime

from models.intent_models import Intent, IntentExtractionResult
from llm.client import call_llm, is_mock_mode
from utils.prompt_templates import get_intent_extraction_messages


# Mock data for demo mode
MOCK_INTENTS = [
    Intent(
        name="Appointment Booking",
        description="Customer wants to schedule, reschedule, or cancel an appointment with the business.",
        complexity="Simple",
        feasibility_score=85,
        sample_queries=[
            "I'd like to book an appointment for tomorrow",
            "Can I reschedule my visit to next week?",
            "What time slots are available on Friday?"
        ],
        high_level_steps=[
            "Greet customer and understand booking request",
            "Check available time slots in calendar system",
            "Confirm customer's preferred date and time",
            "Create appointment in booking system",
            "Send confirmation to customer"
        ]
    ),
    Intent(
        name="Order Status / Tracking",
        description="Customer inquires about the current status or location of their order.",
        complexity="Medium",
        feasibility_score=78,
        sample_queries=[
            "Where is my order #4521?",
            "It's been 5 days and I haven't received my package",
            "Can you share the tracking link?"
        ],
        high_level_steps=[
            "Identify customer and locate order",
            "Fetch current order status from OMS",
            "Retrieve tracking information if shipped",
            "Communicate status clearly to customer",
            "Offer next steps if there are issues"
        ]
    ),
    Intent(
        name="Refund / Cancellation",
        description="Customer requests to return a product, get a refund, or cancel a subscription/order.",
        complexity="Advanced",
        feasibility_score=55,
        sample_queries=[
            "I want to return this product and get a refund",
            "How do I cancel my subscription?",
            "The product was damaged, I need a replacement"
        ],
        high_level_steps=[
            "Verify customer identity and order details",
            "Understand reason for refund/cancellation",
            "Check eligibility based on return policy",
            "Process refund or initiate return",
            "Confirm resolution and timeline to customer"
        ]
    ),
    Intent(
        name="Pricing & Plans",
        description="Customer asks about product pricing, subscription plans, discounts, or billing.",
        complexity="Simple",
        feasibility_score=92,
        sample_queries=[
            "How much does the premium plan cost?",
            "Do you have any discounts for annual billing?",
            "What's included in the basic package?"
        ],
        high_level_steps=[
            "Identify which product/plan customer is asking about",
            "Provide accurate pricing information",
            "Explain features and differences between plans",
            "Share any available promotions",
            "Offer to help with signup if interested"
        ]
    ),
]


def extract_intents(transcript: str) -> IntentExtractionResult:
    """Extract intents from a conversation transcript.
    
    Args:
        transcript: The conversation transcript to analyze.
        
    Returns:
        IntentExtractionResult containing extracted intents.
        
    Raises:
        ValueError: If extraction fails or produces invalid data.
    """
    # Handle empty transcript
    if not transcript or not transcript.strip():
        raise ValueError("Transcript cannot be empty")
    
    # Return mock data if in demo mode
    if is_mock_mode():
        return IntentExtractionResult(
            intents=MOCK_INTENTS,
            original_transcript=transcript,
            extraction_timestamp=datetime.now()
        )
    
    # Prepare messages for LLM call
    messages = get_intent_extraction_messages(transcript)
    
    try:
        # Call LLM for intent extraction
        response = call_llm(
            messages=messages,
            model="gpt-4o",
            temperature=0.3,
            max_tokens=4000,
            json_mode=True
        )
        
        # Parse intents from response
        intents_data = response.get("intents", [])
        
        if not intents_data:
            raise ValueError("No intents found in the transcript")
        
        # Validate and create Intent objects
        intents = []
        for intent_data in intents_data:
            try:
                intent = Intent.model_validate(intent_data)
                intents.append(intent)
            except Exception as e:
                # Log validation error but continue with other intents
                print(f"Warning: Failed to validate intent: {e}")
                continue
        
        if not intents:
            raise ValueError("Failed to parse any valid intents from response")
        
        return IntentExtractionResult(
            intents=intents,
            original_transcript=transcript,
            extraction_timestamp=datetime.now()
        )
        
    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"Intent extraction failed: {str(e)}")


def get_mock_intents() -> List[Intent]:
    """Get mock intents for demo purposes.
    
    Returns:
        List of sample Intent objects.
    """
    return MOCK_INTENTS.copy()
