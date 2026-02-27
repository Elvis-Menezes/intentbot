"""Automation flow generation using LLM."""

from models.intent_models import Intent, AutomationFlow
from llm.client import call_llm, is_mock_mode
from utils.prompt_templates import get_flow_generation_messages


# Mock flow for demo mode
MOCK_FLOW_TEMPLATE = {
    "Appointment Booking": AutomationFlow(
        intent_name="Appointment Booking",
        trigger_conditions=[
            "User mentions 'book', 'schedule', or 'appointment'",
            "User asks about availability or time slots",
            "User wants to reschedule or change existing appointment"
        ],
        entities_required=[
            "preferred_date",
            "preferred_time",
            "service_type",
            "customer_name",
            "contact_number",
            "existing_appointment_id (for reschedule)"
        ],
        steps=[
            "Greet customer and acknowledge booking intent",
            "Ask for preferred date if not provided",
            "Query calendar system for available slots on that date",
            "Present available time slots to customer",
            "Confirm selected slot with customer",
            "Collect or verify customer contact information",
            "Create appointment record in booking system",
            "Send confirmation message with appointment details",
            "Offer to add to customer's calendar"
        ],
        decision_points=[
            "If preferred date is fully booked: Suggest alternative dates",
            "If customer is existing: Retrieve profile automatically",
            "If rescheduling: Check cancellation policy first",
            "If no slots match preference: Offer waitlist option"
        ],
        api_integrations=[
            "Calendar/Booking System API",
            "Customer CRM API",
            "SMS/Email Notification Service"
        ],
        fallback_logic="If unable to find suitable appointment after 3 attempts, offer to have a human agent call back with more options or suggest checking the online booking portal.",
        escalation_logic="Escalate to human agent if: 1) Customer has complex scheduling needs (multiple services), 2) System errors occur during booking, 3) Customer requests to speak with a person, 4) Special accommodations are needed."
    ),
    "Order Status / Tracking": AutomationFlow(
        intent_name="Order Status / Tracking",
        trigger_conditions=[
            "User mentions 'order', 'package', or 'delivery'",
            "User provides an order number or tracking ID",
            "User asks 'where is my' or 'status of'"
        ],
        entities_required=[
            "order_id",
            "customer_email (fallback)",
            "customer_phone (fallback)",
            "tracking_number (if available)"
        ],
        steps=[
            "Acknowledge order status inquiry",
            "Ask for order number if not provided",
            "Validate order exists and belongs to customer",
            "Fetch current order status from Order Management System",
            "Retrieve shipping/tracking information if applicable",
            "Format status update in customer-friendly message",
            "Provide tracking link if package is in transit",
            "Inform of expected delivery date",
            "Ask if customer needs additional help"
        ],
        decision_points=[
            "If order number invalid: Ask to verify or search by email",
            "If order not yet shipped: Explain processing timeline",
            "If order delayed: Apologize and provide new estimate",
            "If order delivered: Confirm delivery date and location",
            "If delivery issue flagged: Offer resolution options"
        ],
        api_integrations=[
            "Order Management System API",
            "Shipping Carrier Tracking APIs (FedEx, UPS, USPS, etc.)",
            "Customer Database"
        ],
        fallback_logic="If order cannot be found after verification attempts, apologize and offer to: 1) Search by email/phone for recent orders, 2) Connect with human agent for manual lookup, 3) Create a support ticket for investigation.",
        escalation_logic="Escalate to human agent if: 1) Package shows delivered but customer claims not received, 2) Order is delayed more than 7 business days, 3) Customer indicates urgent need, 4) Suspected fraud or unauthorized order."
    ),
    "Refund / Cancellation": AutomationFlow(
        intent_name="Refund / Cancellation",
        trigger_conditions=[
            "User mentions 'refund', 'return', or 'money back'",
            "User wants to 'cancel' order or subscription",
            "User reports damaged, defective, or wrong item"
        ],
        entities_required=[
            "order_id",
            "item_id (for partial returns)",
            "reason_for_return",
            "customer_id",
            "original_payment_method",
            "photos (for damage claims)"
        ],
        steps=[
            "Acknowledge refund/cancellation request with empathy",
            "Verify order details and customer identity",
            "Ask for reason (quality, wrong item, changed mind, etc.)",
            "Check return eligibility against policy",
            "Explain return process and requirements",
            "Generate return shipping label if applicable",
            "Initiate refund in payment system",
            "Provide refund timeline expectation",
            "Send confirmation email with return instructions",
            "Schedule follow-up for return receipt confirmation"
        ],
        decision_points=[
            "If outside return window: Explain policy, offer alternatives",
            "If damaged item: Fast-track replacement or refund",
            "If subscription cancel: Offer retention incentives first",
            "If partial order return: Calculate partial refund amount",
            "If high-value customer: Consider policy exceptions"
        ],
        api_integrations=[
            "Order Management System",
            "Payment Gateway API",
            "Shipping Label Generation API",
            "Customer CRM (for history/value check)",
            "Email Service"
        ],
        fallback_logic="If automated refund cannot be processed (edge cases, system limitations, policy exceptions), create a priority support ticket with all collected information and promise callback within 24 hours.",
        escalation_logic="Escalate to human agent if: 1) Refund amount exceeds auto-approval threshold, 2) Customer disputes return eligibility, 3) Fraud indicators detected, 4) Customer requests manager, 5) Legal/compliance concerns arise."
    ),
    "Pricing & Plans": AutomationFlow(
        intent_name="Pricing & Plans",
        trigger_conditions=[
            "User asks about 'price', 'cost', or 'how much'",
            "User mentions 'plan', 'package', or 'subscription'",
            "User asks about 'discount', 'promotion', or 'deal'"
        ],
        entities_required=[
            "product_or_plan_of_interest",
            "billing_cycle_preference (monthly/annual)",
            "current_plan (if upgrading)",
            "team_size (for business plans)"
        ],
        steps=[
            "Acknowledge pricing inquiry",
            "Clarify which product or plan they're interested in",
            "Present relevant pricing information clearly",
            "Highlight key features at each tier",
            "Mention any current promotions or discounts",
            "Compare plans if customer is deciding",
            "Answer specific feature questions",
            "Offer to help with signup if interested",
            "Provide link to detailed pricing page"
        ],
        decision_points=[
            "If asking about specific plan: Focus on that plan's value",
            "If comparing plans: Create clear comparison table",
            "If asking about discount: Check for applicable promotions",
            "If enterprise needs: Route to sales team",
            "If current customer: Show upgrade path and savings"
        ],
        api_integrations=[
            "Product Catalog API",
            "Promotion/Discount Engine",
            "CRM (for existing customer pricing)"
        ],
        fallback_logic="If pricing question cannot be answered (custom enterprise quote needed, product not found), collect customer contact information and promise sales team follow-up within 1 business day.",
        escalation_logic="Escalate to sales team if: 1) Enterprise/custom pricing requested, 2) Large team size (50+ seats), 3) Customer wants to negotiate, 4) Complex bundling requirements, 5) Questions about contracts/commitments."
    ),
}


def generate_flow(intent: Intent, transcript: str) -> AutomationFlow:
    """Generate an automation flow for the selected intent.
    
    Args:
        intent: The selected Intent to generate a flow for.
        transcript: The original conversation transcript for context.
        
    Returns:
        AutomationFlow containing the generated automation plan.
        
    Raises:
        ValueError: If flow generation fails or produces invalid data.
    """
    # Return mock flow if in demo mode
    if is_mock_mode():
        # Try to find a matching mock flow, otherwise use a modified template
        if intent.name in MOCK_FLOW_TEMPLATE:
            return MOCK_FLOW_TEMPLATE[intent.name]
        
        # Generate a generic flow based on intent data
        return AutomationFlow(
            intent_name=intent.name,
            trigger_conditions=[
                f"User mentions keywords related to '{intent.name}'",
                "User describes a situation matching this intent",
                f"Intent classifier confidence > 0.8 for '{intent.name}'"
            ],
            entities_required=[
                "customer_id",
                "request_details",
                "preferred_resolution"
            ],
            steps=intent.high_level_steps + [
                "Confirm resolution with customer",
                "Log interaction for analytics"
            ],
            decision_points=[
                "If required information missing: Ask clarifying questions",
                "If customer seems frustrated: Offer human escalation",
                "If edge case detected: Route to specialist team"
            ],
            api_integrations=[
                "Customer Database",
                "Core Business System API"
            ],
            fallback_logic=f"If unable to resolve {intent.name} automatically, create a support ticket with all gathered context and connect customer with appropriate human agent.",
            escalation_logic=f"Escalate to human agent if: 1) Automation confidence drops below threshold, 2) Customer explicitly requests human help, 3) Issue complexity exceeds automation scope, 4) Sensitive situation detected."
        )
    
    # Prepare messages for LLM call
    messages = get_flow_generation_messages(
        intent_name=intent.name,
        intent_description=intent.description,
        intent_complexity=intent.complexity,
        feasibility_score=intent.feasibility_score,
        sample_queries=intent.sample_queries,
        high_level_steps=intent.high_level_steps,
        transcript=transcript
    )
    
    try:
        # Call LLM for flow generation
        response = call_llm(
            messages=messages,
            model="gpt-4o",
            temperature=0.4,
            max_tokens=4000,
            json_mode=True
        )
        
        # Validate and create AutomationFlow object
        flow = AutomationFlow.model_validate(response)
        
        return flow
        
    except Exception as e:
        raise ValueError(f"Flow generation failed: {str(e)}")


def get_mock_flow(intent_name: str) -> AutomationFlow:
    """Get a mock flow for demo purposes.
    
    Args:
        intent_name: Name of the intent to get mock flow for.
        
    Returns:
        AutomationFlow for the specified intent.
    """
    if intent_name in MOCK_FLOW_TEMPLATE:
        return MOCK_FLOW_TEMPLATE[intent_name]
    
    # Return a generic mock flow
    return AutomationFlow(
        intent_name=intent_name,
        trigger_conditions=["User expresses this intent"],
        entities_required=["customer_id", "request_details"],
        steps=["Acknowledge request", "Process request", "Confirm resolution"],
        decision_points=["If unclear: Ask for clarification"],
        api_integrations=["Core System API"],
        fallback_logic="Connect to human agent if automation fails",
        escalation_logic="Escalate when customer requests human help"
    )
