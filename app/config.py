"""Configuration management using Pydantic Settings."""

import os
from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # API Keys
    groq_api_key: Optional[str] = Field(default=None, description="Groq API Key")
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API Key")
    tavily_api_key: Optional[str] = Field(default=None, description="Tavily API Key")

    # Server Configuration
    host: str = Field(default="127.0.0.1", description="Server host")
    port: int = Field(default=9999, description="Server port")
    api_url: str = Field(default="http://127.0.0.1:9999", description="API base URL")

    # Allowed Models
    allowed_models_groq: List[str] = Field(
        default=["llama-3.3-70b-versatile", "mixtral-8x7b-32768"],
        description="Allowed Groq models",
    )
    allowed_models_openai: List[str] = Field(
        default=["gpt-4o-mini"],
        description="Allowed OpenAI models",
    )

    # Search Configuration
    tavily_max_results: int = Field(default=2, description="Max results from Tavily search")

    # Request Configuration
    max_message_length: int = Field(default=10000, description="Maximum message length")
    request_timeout: int = Field(default=300, description="Request timeout in seconds")
    max_concurrent_requests: int = Field(default=10, description="Max concurrent requests")

    # Rate Limiting
    rate_limit_per_minute: int = Field(default=60, description="Rate limit per minute per IP")
    rate_limit_per_hour: int = Field(default=1000, description="Rate limit per hour per IP")

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: Optional[str] = Field(default=None, description="Log file path")

    # Caching
    enable_caching: bool = Field(default=True, description="Enable response caching")
    cache_ttl: int = Field(default=3600, description="Cache TTL in seconds")

    # Environment
    environment: str = Field(default="development", description="Environment (development/production)")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v.upper()

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """Validate environment."""
        valid_envs = ["development", "production", "test"]
        if v.lower() not in valid_envs:
            raise ValueError(f"Environment must be one of {valid_envs}")
        return v.lower()

    def get_all_allowed_models(self) -> List[str]:
        """Get all allowed model names."""
        return self.allowed_models_groq + self.allowed_models_openai

    def validate_api_keys(self) -> dict:
        """Validate that required API keys are set."""
        missing_keys = []
        if not self.groq_api_key:
            missing_keys.append("GROQ_API_KEY")
        if not self.openai_api_key:
            missing_keys.append("OPENAI_API_KEY")
        if not self.tavily_api_key:
            missing_keys.append("TAVILY_API_KEY")

        return {
            "valid": len(missing_keys) == 0,
            "missing_keys": missing_keys,
        }


# Global settings instance
settings = Settings()


