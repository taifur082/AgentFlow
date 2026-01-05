"""Custom exceptions for the application."""


class BaseAppException(Exception):
    """Base exception for all application exceptions."""

    def __init__(self, message: str, status_code: int = 500):
        """Initialize exception."""
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class ValidationError(BaseAppException):
    """Exception for validation errors."""

    def __init__(self, message: str):
        """Initialize validation error."""
        super().__init__(message, status_code=400)


class APIKeyError(BaseAppException):
    """Exception for API key errors."""

    def __init__(self, message: str):
        """Initialize API key error."""
        super().__init__(message, status_code=401)


class ModelNotFoundError(BaseAppException):
    """Exception for model not found errors."""

    def __init__(self, message: str):
        """Initialize model not found error."""
        super().__init__(message, status_code=404)


class RateLimitError(BaseAppException):
    """Exception for rate limit errors."""

    def __init__(self, message: str):
        """Initialize rate limit error."""
        super().__init__(message, status_code=429)


class AgentError(BaseAppException):
    """Exception for agent-related errors."""

    def __init__(self, message: str):
        """Initialize agent error."""
        super().__init__(message, status_code=500)


class TimeoutError(BaseAppException):
    """Exception for timeout errors."""

    def __init__(self, message: str):
        """Initialize timeout error."""
        super().__init__(message, status_code=504)


