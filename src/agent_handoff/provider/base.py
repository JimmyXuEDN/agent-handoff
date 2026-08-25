"""Abstract LLM provider interface."""

from abc import ABC, abstractmethod
from pydantic import BaseModel


class LLMResponse(BaseModel):
    """LLM response wrapper."""

    content: str
    model: str
    usage: dict | None = None


class LLMProvider(ABC):
    """Abstract LLM provider interface.

    All providers must implement generate() method.
    API keys and endpoints are configured via environment variables.
    """

    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str | None = None,
        temperature: float = 0.0,
    ) -> LLMResponse:
        """Generate a response from the LLM.

        Args:
            system_prompt: System prompt
            user_prompt: User prompt
            model: Model override (optional)
            temperature: Temperature for generation

        Returns:
            LLMResponse with content and metadata
        """
        ...

    @abstractmethod
    def validate(self) -> bool:
        """Validate provider configuration.

        Returns:
            True if provider is properly configured
        """
        ...
