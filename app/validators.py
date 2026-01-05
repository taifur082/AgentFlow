"""Input validation utilities."""

import re
from typing import List
from app.config import settings
from app.exceptions import ValidationError


def sanitize_input(text: str, max_length: int = None) -> str:
    """
    Sanitize user input to prevent injection attacks.

    Args:
        text: Input text to sanitize
        max_length: Maximum allowed length (uses config default if None)

    Returns:
        Sanitized text

    Raises:
        ValidationError: If input is invalid
    """
    if not isinstance(text, str):
        raise ValidationError("Input must be a string")

    # Remove null bytes and control characters (except newlines and tabs)
    text = re.sub(r"[\x00-\x08\x0B-\x0C\x0E-\x1F]", "", text)

    # Trim whitespace
    text = text.strip()

    # Check length
    max_len = max_length or settings.max_message_length
    if len(text) > max_len:
        raise ValidationError(f"Input exceeds maximum length of {max_len} characters")

    if len(text) == 0:
        raise ValidationError("Input cannot be empty")

    return text


def validate_model_name(model_name: str, provider: str) -> None:
    """
    Validate model name against allowed models.

    Args:
        model_name: Model name to validate
        provider: Provider name (Groq or OpenAI)

    Raises:
        ValidationError: If model is not allowed
    """
    if provider == "Groq":
        allowed = settings.allowed_models_groq
    elif provider == "OpenAI":
        allowed = settings.allowed_models_openai
    else:
        raise ValidationError(f"Invalid provider: {provider}")

    if model_name not in allowed:
        raise ValidationError(
            f"Model '{model_name}' is not allowed for provider '{provider}'. "
            f"Allowed models: {', '.join(allowed)}"
        )


def validate_messages(messages: List[str]) -> List[str]:
    """
    Validate and sanitize list of messages.

    Args:
        messages: List of message strings

    Returns:
        List of sanitized messages

    Raises:
        ValidationError: If messages are invalid
    """
    if not isinstance(messages, list):
        raise ValidationError("Messages must be a list")

    if len(messages) == 0:
        raise ValidationError("Messages list cannot be empty")

    if len(messages) > 100:  # Reasonable limit
        raise ValidationError("Too many messages in request (max 100)")

    sanitized = []
    for i, msg in enumerate(messages):
        try:
            sanitized.append(sanitize_input(msg))
        except ValidationError as e:
            raise ValidationError(f"Message {i + 1} validation failed: {str(e)}")

    return sanitized


def validate_system_prompt(prompt: str) -> str:
    """
    Validate system prompt.

    Args:
        prompt: System prompt text

    Returns:
        Sanitized prompt

    Raises:
        ValidationError: If prompt is invalid
    """
    # System prompts can be longer
    return sanitize_input(prompt, max_length=5000)


