"""LLM provider abstraction for benchmark runner."""

from agent_handoff.provider.base import LLMProvider
from agent_handoff.provider.openai import OpenAIProvider

__all__ = ["LLMProvider", "OpenAIProvider"]
