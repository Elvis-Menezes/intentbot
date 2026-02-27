"""OpenAI client wrapper with retry logic and mock mode support."""

import os
import json
import re
from pathlib import Path
from typing import Optional, List, Dict, Any

from dotenv import load_dotenv
from openai import OpenAI
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

# Load environment variables from project root (works regardless of CWD)
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=_env_path)

# Global client instance
_client: Optional[OpenAI] = None
_is_mock_mode: bool = False


def is_mock_mode() -> bool:
    """Check if the application is running in mock mode.
    
    Returns:
        True if no API key is configured, False otherwise.
    """
    global _is_mock_mode
    api_key = os.getenv("OPENAI_API_KEY", "")
    _is_mock_mode = not api_key or api_key == "your-openai-api-key-here"
    return _is_mock_mode


def get_llm_client() -> Optional[OpenAI]:
    """Get or create the OpenAI client instance.
    
    Returns:
        OpenAI client instance or None if in mock mode.
    """
    global _client
    
    if is_mock_mode():
        return None
    
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        _client = OpenAI(api_key=api_key)
    
    return _client


def extract_json_from_response(content: str) -> str:
    """Extract JSON from LLM response, handling markdown code blocks.
    
    Args:
        content: Raw response content from LLM.
        
    Returns:
        Cleaned JSON string.
    """
    # Try to extract JSON from markdown code blocks
    json_pattern = r"```(?:json)?\s*([\s\S]*?)```"
    matches = re.findall(json_pattern, content)
    
    if matches:
        return matches[0].strip()
    
    # If no code blocks, assume the entire content is JSON
    return content.strip()


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((Exception,)),
    reraise=True
)
def call_llm(
    messages: List[Dict[str, str]],
    model: str = "gpt-4o",
    temperature: float = 0.3,
    max_tokens: int = 4000,
    json_mode: bool = True
) -> Dict[str, Any]:
    """Call the OpenAI API with retry logic.
    
    Args:
        messages: List of message dictionaries for the chat completion.
        model: The model to use for completion.
        temperature: Sampling temperature (0-2).
        max_tokens: Maximum tokens in the response.
        json_mode: Whether to request JSON output format.
        
    Returns:
        Parsed JSON response from the LLM.
        
    Raises:
        ValueError: If response cannot be parsed as JSON.
        Exception: If API call fails after retries.
    """
    client = get_llm_client()
    
    if client is None:
        raise ValueError("OpenAI client not initialized. Check API key.")
    
    # Prepare API call arguments
    api_args = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    
    # Add JSON response format if requested and supported
    if json_mode:
        api_args["response_format"] = {"type": "json_object"}
    
    # Make the API call
    response = client.chat.completions.create(**api_args)
    
    # Extract content
    content = response.choices[0].message.content
    
    if not content:
        raise ValueError("Empty response from LLM")
    
    # Parse JSON
    try:
        cleaned_content = extract_json_from_response(content)
        return json.loads(cleaned_content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse LLM response as JSON: {str(e)}\nResponse: {content[:500]}")


def get_model_info() -> Dict[str, Any]:
    """Get information about the current LLM configuration.
    
    Returns:
        Dictionary with model configuration info.
    """
    return {
        "mock_mode": is_mock_mode(),
        "model": "gpt-4o" if not is_mock_mode() else "mock",
        "api_configured": not is_mock_mode(),
    }
