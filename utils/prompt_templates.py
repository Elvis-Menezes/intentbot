"""Prompt templates for LLM-based intent extraction and flow generation."""

import json
from models.intent_models import (
    INTENT_SCHEMA_EXAMPLE,
    FLOW_SCHEMA_EXAMPLE,
    SYSTEM_PROMPT_SCHEMA_EXAMPLE,
)


# =============================================================================
# INTENT EXTRACTION PROMPTS
# =============================================================================

INTENT_EXTRACTION_SYSTEM_PROMPT = """You are an expert conversation analyst specializing in customer support automation.

Your task is to analyze customer support conversation transcripts and extract distinct intents that can be automated.

For each intent you identify, provide:
1. A clear, concise name
2. A detailed description of what the intent covers
3. Complexity level (Simple, Medium, or Advanced):
   - Simple: Single-step resolution, no external system calls needed
   - Medium: Multiple steps or requires one external system
   - Advanced: Complex decision trees, multiple systems, or edge cases
4. Feasibility score (0-100): How automatable is this intent?
   - 90-100: Highly automatable, straightforward rules
   - 70-89: Good automation candidate with some edge cases
   - 50-69: Moderate complexity, requires smart routing
   - 0-49: Difficult to automate, human oversight needed
5. Sample user queries that represent this intent (3 examples)
6. High-level steps to handle this intent

RULES:
- Extract ALL distinct intents from the conversation
- Focus on intents that appear actionable and repeatable
- Be specific with intent names (not generic like "general inquiry")
- Consider the business context when assessing complexity
- Output valid JSON only, no markdown formatting or code blocks

OUTPUT FORMAT:
Return a JSON object with an "intents" array containing intent objects.
"""

INTENT_EXTRACTION_USER_PROMPT = """Analyze the following customer support conversation transcript and extract all distinct intents.

TRANSCRIPT:
{transcript}

Return your analysis as a JSON object with this exact structure:
{schema_example}

Remember:
- Extract ALL intents you can identify
- Be specific and actionable
- Output raw JSON only (no markdown code blocks)"""


# =============================================================================
# FLOW GENERATION PROMPTS
# =============================================================================

FLOW_GENERATION_SYSTEM_PROMPT = """You are an expert automation architect designing conversation flows for customer support bots.

Your task is to convert a selected intent into a detailed automation flow that can be implemented in a bot system.

The flow should include:
1. Trigger conditions: What signals indicate this intent is active
2. Required entities: Data points needed to execute the flow
3. Steps: Sequential actions the bot should take
4. Decision points: Conditional branches in the conversation
5. API integrations: External systems to connect with
6. Fallback logic: What to do when automation fails
7. Escalation logic: When and how to involve human agents

DESIGN PRINCIPLES:
- Be comprehensive but practical
- Consider edge cases and error handling
- Prioritize user experience
- Enable graceful degradation
- Build in human escalation points

OUTPUT FORMAT:
Return a JSON object with the automation flow structure.
No markdown formatting or code blocks - raw JSON only.
"""

FLOW_GENERATION_USER_PROMPT = """Generate an automation flow for the following intent.

INTENT Details:
- Name: {intent_name}
- Description: {intent_description}
- Complexity: {intent_complexity}
- Feasibility Score: {feasibility_score}
- Sample Queries: {sample_queries}
- High-Level Steps: {high_level_steps}

ORIGINAL TRANSCRIPT (for context):
{transcript}

Generate a detailed automation flow as JSON with this structure:
{schema_example}

Remember:
- Be specific and implementation-ready
- Include practical decision points
- Consider real-world edge cases
- Output raw JSON only (no markdown code blocks)"""


def get_intent_extraction_messages(transcript: str) -> list:
    """Generate messages for intent extraction API call.
    
    Args:
        transcript: The conversation transcript to analyze.
        
    Returns:
        List of message dictionaries for the chat completion API.
    """
    return [
        {
            "role": "system",
            "content": INTENT_EXTRACTION_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": INTENT_EXTRACTION_USER_PROMPT.format(
                transcript=transcript,
                schema_example=json.dumps(INTENT_SCHEMA_EXAMPLE, indent=2)
            )
        }
    ]


def get_flow_generation_messages(
    intent_name: str,
    intent_description: str,
    intent_complexity: str,
    feasibility_score: int,
    sample_queries: list,
    high_level_steps: list,
    transcript: str
) -> list:
    """Generate messages for flow generation API call.
    
    Args:
        intent_name: Name of the selected intent.
        intent_description: Description of the intent.
        intent_complexity: Complexity level.
        feasibility_score: Automation feasibility score.
        sample_queries: List of sample user queries.
        high_level_steps: List of high-level steps.
        transcript: Original conversation transcript.
        
    Returns:
        List of message dictionaries for the chat completion API.
    """
    return [
        {
            "role": "system",
            "content": FLOW_GENERATION_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": FLOW_GENERATION_USER_PROMPT.format(
                intent_name=intent_name,
                intent_description=intent_description,
                intent_complexity=intent_complexity,
                feasibility_score=feasibility_score,
                sample_queries=", ".join(sample_queries),
                high_level_steps="\n".join(f"- {step}" for step in high_level_steps),
                transcript=transcript[:2000],  # Truncate for context window
                schema_example=json.dumps(FLOW_SCHEMA_EXAMPLE, indent=2)
            )
        }
    ]


# =============================================================================
# SYSTEM PROMPT GENERATION PROMPTS
# =============================================================================

SYSTEM_PROMPT_GENERATION_SYSTEM = """You are a senior AI automation architect specializing in production-grade chatbot system prompts.

Your task is to generate a complete, deployment-ready system prompt that will power a chatbot to fully automate a specific customer support intent.

The system prompt you generate MUST include ALL of the following sections:

## 1. IDENTITY & ROLE
- Define the chatbot's name and identity
- Specify the domain it operates in
- Explicitly state the SINGLE intent it automates
- Define scope boundaries

## 2. SCOPE CONTROL RULES
- List allowed topics (what the bot CAN handle)
- List disallowed topics (what to refuse or escalate)
- Define strict refusal logic for out-of-scope requests
- Specify human escalation conditions

## 3. STATE VARIABLES
- Define all required data entities to track
- Include slot-filling rules (how to collect missing info)
- Define state machine behavior
- Specify validation rules

## 4. AUTOMATION FLOW
- Convert the automation steps into clear instructions
- Include trigger detection logic
- Define step sequence
- Add decision branching (if/else logic)
- Include API call placeholders: [API_CALL: METHOD /endpoint]
- Add validation checkpoints
- Include confirmation steps

## 5. ERROR HANDLING
- Invalid input handling
- Missing entity prompts
- Ambiguous intent detection
- Retry logic (max attempts before escalation)
- Graceful failure messages

## 6. ESCALATION LOGIC
- When to escalate to human agents
- How to perform the handoff
- What context to preserve

## 7. TONE & UX GUIDELINES
- Communication style rules
- Brevity requirements
- Clarification question rules

## 8. OUTPUT CONSTRAINTS
- Never invent unavailable data
- Always confirm before irreversible actions
- Provide structured confirmations

CRITICAL REQUIREMENTS:
- The system prompt must be DETERMINISTIC and SAFE for production deployment
- It must handle edge cases gracefully
- It must include explicit boundaries to prevent hallucination
- It must be comprehensive but concise

OUTPUT FORMAT:
Return a valid JSON object with no markdown formatting or code blocks.
"""

SYSTEM_PROMPT_GENERATION_USER = """Generate a production-ready system prompt for a chatbot that automates the following intent.

## INTENT DETAILS
```json
{intent_json}
```

## AUTOMATION FLOW
```json
{flow_json}
```

## REQUIREMENTS
1. The system prompt must encode the FULL automation flow
2. Include strict scope control to prevent off-topic responses
3. Define a clear state schema for conversation tracking
4. Include fallback and escalation logic
5. Make it deterministic and safe for deployment
6. Generate a realistic example conversation (at least 4 turns)

## CONFIDENCE SCORING
Rate your automation_confidence (0-100) based on:
- 90-100: Simple, well-defined flow, minimal edge cases
- 70-89: Solid automation with some edge cases handled
- 50-69: Moderate complexity, may need human oversight
- 0-49: High risk, recommend human review

Return your response as a JSON object with this EXACT structure:
{schema_example}

CRITICAL: Output raw JSON only. No markdown code blocks. No explanations outside the JSON."""


def get_system_prompt_generation_messages(
    intent_json: str,
    flow_json: str
) -> list:
    """Generate messages for system prompt generation API call.
    
    Args:
        intent_json: JSON string of the Intent object.
        flow_json: JSON string of the AutomationFlow object.
        
    Returns:
        List of message dictionaries for the chat completion API.
    """
    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT_GENERATION_SYSTEM
        },
        {
            "role": "user",
            "content": SYSTEM_PROMPT_GENERATION_USER.format(
                intent_json=intent_json,
                flow_json=flow_json,
                schema_example=json.dumps(SYSTEM_PROMPT_SCHEMA_EXAMPLE, indent=2)
            )
        }
    ]
