"""Tests for agent service."""

import pytest
from app.services.agent_service import AgentService
from app.exceptions import AgentError, ValidationError


@pytest.fixture
def agent_service():
    """Create agent service instance."""
    return AgentService()


def test_agent_service_initialization(agent_service):
    """Test agent service initialization."""
    assert agent_service is not None
    assert hasattr(agent_service, "_llm_cache")


def test_get_llm_caching(agent_service):
    """Test LLM instance caching."""
    # This would require API keys, so we'll skip in unit tests
    # In integration tests, we'd test actual LLM creation
    pass


def test_validate_model_name():
    """Test model name validation."""
    from app.validators import validate_model_name

    # Valid cases
    validate_model_name("llama-3.3-70b-versatile", "Groq")
    validate_model_name("gpt-4o-mini", "OpenAI")

    # Invalid cases
    with pytest.raises(ValidationError):
        validate_model_name("invalid-model", "Groq")

    with pytest.raises(ValidationError):
        validate_model_name("gpt-4o-mini", "InvalidProvider")


