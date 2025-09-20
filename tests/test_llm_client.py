"""
Unit tests for the LLM client implementations.
"""

import pytest
from unittest.mock import patch, AsyncMock
import os

from llm_client import OpenAIClient, HuggingFaceClient, get_llm_client


class TestOpenAIClient:
    """Test cases for OpenAI client."""
    
    @pytest.fixture
    def openai_client(self):
        """Create OpenAI client for testing."""
        return OpenAIClient(api_key="test-key", model="gpt-3.5-turbo")
    
    @pytest.mark.asyncio
    async def test_process_text_success(self, openai_client):
        """Test successful text processing with OpenAI."""
        # Mock the client's chat completions
        mock_response = AsyncMock()
        mock_response.choices = [AsyncMock()]
        mock_response.choices[0].message.content = "Test response"
        openai_client.client.chat.completions.create = AsyncMock(return_value=mock_response)
        
        # Test
        result = await openai_client.process_text("Test input")
        
        # Assertions
        assert result == "Test response"
        openai_client.client.chat.completions.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_process_text_error(self, openai_client):
        """Test OpenAI client error handling."""
        # Setup mock to raise exception
        openai_client.client.chat.completions.create = AsyncMock(side_effect=Exception("API error"))
        
        # Test
        with pytest.raises(RuntimeError) as exc_info:
            await openai_client.process_text("Test input")
        
        assert "OpenAI API error" in str(exc_info.value)


class TestHuggingFaceClient:
    """Test cases for HuggingFace client."""
    
    @pytest.fixture
    def hf_client(self):
        """Create HuggingFace client for testing."""
        return HuggingFaceClient(model_name="test-model")
    
    @pytest.mark.asyncio
    async def test_process_text(self, hf_client):
        """Test HuggingFace client text processing."""
        result = await hf_client.process_text("Test input text")
        
        assert result == "[HuggingFace Placeholder] Processed: Test input text..."


class TestLLMClientFactory:
    """Test cases for LLM client factory function."""
    
    @patch.dict(os.environ, {"LLM_CLIENT": "openai", "OPENAI_API_KEY": "test-key"})
    def test_get_openai_client(self):
        """Test getting OpenAI client from factory."""
        client = get_llm_client()
        assert isinstance(client, OpenAIClient)
    
    @patch.dict(os.environ, {"LLM_CLIENT": "huggingface"})
    def test_get_huggingface_client(self):
        """Test getting HuggingFace client from factory."""
        client = get_llm_client()
        assert isinstance(client, HuggingFaceClient)
    
    @patch.dict(os.environ, {"LLM_CLIENT": "invalid"})
    def test_get_invalid_client(self):
        """Test getting invalid client type raises error."""
        with pytest.raises(ValueError) as exc_info:
            get_llm_client()
        
        assert "Unsupported LLM client type" in str(exc_info.value)
    
    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"}, clear=True)
    def test_get_default_client(self):
        """Test getting default client when no env var is set."""
        client = get_llm_client()
        assert isinstance(client, OpenAIClient)
