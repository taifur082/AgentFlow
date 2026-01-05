"""Tests for validators."""

import pytest
from app.validators import (
    sanitize_input,
    validate_model_name,
    validate_messages,
    validate_system_prompt,
)
from app.exceptions import ValidationError


def test_sanitize_input():
    """Test input sanitization."""
    # Normal input
    assert sanitize_input("Hello world") == "Hello world"

    # Input with control characters
    result = sanitize_input("Hello\x00world")
    assert "\x00" not in result

    # Empty input
    with pytest.raises(ValidationError):
        sanitize_input("")

    # Too long input
    long_input = "a" * 10001
    with pytest.raises(ValidationError):
        sanitize_input(long_input)


def test_validate_model_name():
    """Test model name validation."""
    # Valid models
    validate_model_name("llama-3.3-70b-versatile", "Groq")
    validate_model_name("gpt-4o-mini", "OpenAI")

    # Invalid model
    with pytest.raises(ValidationError):
        validate_model_name("invalid-model", "Groq")

    # Invalid provider
    with pytest.raises(ValidationError):
        validate_model_name("gpt-4o-mini", "InvalidProvider")


def test_validate_messages():
    """Test message validation."""
    # Valid messages
    result = validate_messages(["Hello", "World"])
    assert len(result) == 2

    # Empty list
    with pytest.raises(ValidationError):
        validate_messages([])

    # Too many messages
    many_messages = ["msg"] * 101
    with pytest.raises(ValidationError):
        validate_messages(many_messages)

    # Invalid type
    with pytest.raises(ValidationError):
        validate_messages("not a list")


def test_validate_system_prompt():
    """Test system prompt validation."""
    # Valid prompt
    result = validate_system_prompt("You are helpful")
    assert result == "You are helpful"

    # Empty prompt (should be allowed)
    result = validate_system_prompt("")
    assert result == ""


