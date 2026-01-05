"""Request and response models."""

from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
from app.validators import validate_messages, validate_system_prompt, validate_model_name


class RequestState(BaseModel):
    """Request model for chat endpoint."""

    model_name: str = Field(..., description="Model name to use")
    model_provider: str = Field(..., description="Provider (Groq or OpenAI)")
    system_prompt: str = Field(default="", description="System prompt for the agent")
    messages: List[str] = Field(..., description="List of messages")
    allow_search: bool = Field(default=False, description="Enable web search")
    conversation_id: Optional[str] = Field(default=None, description="Conversation ID for context")
    use_rag: bool = Field(default=False, description="Use RAG with uploaded documents")

    @field_validator("model_provider")
    @classmethod
    def validate_provider(cls, v: str) -> str:
        """Validate provider."""
        if v not in ["Groq", "OpenAI"]:
            raise ValueError("Provider must be 'Groq' or 'OpenAI'")
        return v

    @field_validator("model_name", "system_prompt", "messages")
    @classmethod
    def validate_fields(cls, v, info):
        """Validate fields using custom validators."""
        field_name = info.field_name

        if field_name == "model_name":
            # Will be validated with provider in the endpoint
            return v
        elif field_name == "system_prompt":
            return validate_system_prompt(v) if v else ""
        elif field_name == "messages":
            return validate_messages(v)
        return v


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""

    response: str = Field(..., description="AI agent response")
    conversation_id: Optional[str] = Field(default=None, description="Conversation ID")
    model_used: str = Field(..., description="Model that was used")
    search_used: bool = Field(default=False, description="Whether search was used")
    tokens_used: Optional[int] = Field(default=None, description="Tokens used in request")
    rag_used: bool = Field(default=False, description="Whether RAG was used")


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str = Field(..., description="Error message")
    status_code: int = Field(..., description="HTTP status code")
    detail: Optional[str] = Field(default=None, description="Additional error details")


class FileUploadResponse(BaseModel):
    """Response model for file upload."""

    success: bool = Field(..., description="Upload success status")
    message: str = Field(..., description="Status message")
    chunks: int = Field(default=0, description="Number of document chunks created")
    conversation_id: str = Field(..., description="Conversation ID")
