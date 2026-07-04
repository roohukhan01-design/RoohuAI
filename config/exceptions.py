"""Custom exception classes for Roohu AI."""


class RoohuError(Exception):
    """Base exception for Roohu AI errors."""

    def __init__(self, message: str, details: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def __str__(self) -> str:
        if self.details:
            return f"{self.message} | Details: {self.details}"
        return self.message


class ConfigurationError(RoohuError):
    """Raised when configuration is invalid or missing."""


class ToolExecutionError(RoohuError):
    """Raised when a tool fails to execute."""


class MemoryError(RoohuError):
    """Raised when memory operations fail."""


class PlanningError(RoohuError):
    """Raised when plan generation fails."""


class OrchestrationError(RoohuError):
    """Raised when multi-agent orchestration fails."""


class AgentError(RoohuError):
    """Raised when an agent fails to respond."""


class LLMError(RoohuError):
    """Raised when LLM API call fails."""


class SecurityError(RoohuError):
    """Raised when unsafe code is detected."""
