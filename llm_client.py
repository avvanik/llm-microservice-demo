"""
LLM client abstraction for the microservice demo.
Supports both OpenAI and HuggingFace (placeholder) for easy testing and
mocking.
"""

import os
from abc import ABC, abstractmethod
from typing import Optional

import openai


class LLMClient(ABC):
    """Abstract base class for LLM clients."""

    @abstractmethod
    async def process_text(self, text: str) -> str:
        """Process input text and return LLM response."""
        pass


class OpenAIClient(LLMClient):
    """OpenAI API client implementation."""

    def __init__(
        self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"
    ):
        self.client = openai.AsyncOpenAI(
            api_key=api_key or os.getenv("OPENAI_API_KEY")
        )
        self.model = model

    async def process_text(self, text: str) -> str:
        """Process text using OpenAI API."""
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a helpful assistant that processes and "
                            "summarizes text."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Please process and summarize the following "
                            f"text: {text}"
                        ),
                    },
                ],
                max_tokens=500,
                temperature=0.7,
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {str(e)}")


class HuggingFaceClient(LLMClient):
    """HuggingFace client implementation (placeholder for demo)."""

    def __init__(self, model_name: str = "microsoft/DialoGPT-medium"):
        self.model_name = model_name

    async def process_text(self, text: str) -> str:
        """Process text using HuggingFace (placeholder implementation)."""
        # This is a placeholder implementation
        # In a real scenario, you would use transformers library
        return f"[HuggingFace Placeholder] Processed: {text[:100]}..."


def get_llm_client() -> LLMClient:
    """
    Factory function to get the appropriate LLM client.
    Uses environment variables to determine which client to use.
    """
    client_type = os.getenv("LLM_CLIENT", "openai").lower()

    if client_type == "openai":
        return OpenAIClient()
    elif client_type == "huggingface":
        return HuggingFaceClient()
    else:
        raise ValueError(f"Unsupported LLM client type: {client_type}")
