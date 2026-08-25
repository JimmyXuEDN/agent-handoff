"""OpenAI-compatible LLM provider."""

import os
from typing import Any

from agent_handoff.provider.base import LLMProvider, LLMResponse


class OpenAIProvider(LLMProvider):
    """OpenAI-compatible provider.

    Reads configuration from environment variables:
    - OPENAI_API_KEY: API key
    - OPENAI_API_BASE: API endpoint (optional, defaults to api.openai.com)
    - OPENAI_MODEL: Default model (optional)
    """

    def __init__(
        self,
        api_key: str | None = None,
        api_base: str | None = None,
        default_model: str | None = None,
    ):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.api_base = api_base or os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
        self.default_model = default_model or os.getenv("OPENAI_MODEL", "gpt-4")

    def validate(self) -> bool:
        """Check if API key is configured."""
        return bool(self.api_key)

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str | None = None,
        temperature: float = 0.0,
    ) -> LLMResponse:
        """Generate response using OpenAI-compatible API.

        Args:
            system_prompt: System prompt
            user_prompt: User prompt
            model: Model override
            temperature: Temperature for generation

        Returns:
            LLMResponse with generated content

        Raises:
            RuntimeError: If API call fails
        """
        if not self.validate():
            raise RuntimeError("OpenAI API key not configured. Set OPENAI_API_KEY environment variable.")

        try:
            import httpx
        except ImportError:
            raise RuntimeError("httpx not installed. Run: pip install httpx")

        model = model or self.default_model

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
        }

        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(
                    f"{self.api_base}/chat/completions",
                    headers=headers,
                    json=payload,
                )

                if response.status_code != 200:
                    raise RuntimeError(f"API error: {response.status_code} - {response.text}")

                data = response.json()

                return LLMResponse(
                    content=data["choices"][0]["message"]["content"],
                    model=data.get("model", model),
                    usage=data.get("usage"),
                )
        except Exception as e:
            raise RuntimeError(f"LLM generation failed: {e}")
