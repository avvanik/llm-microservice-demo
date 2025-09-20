"""
Unit tests for the main FastAPI application.
"""

import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from main import app
from llm_client import get_llm_client


def test_root_endpoint(client: TestClient):
    """Test the root endpoint returns correct message."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "LLM Microservice Demo is running!"}


def test_health_check(client: TestClient):
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "llm-microservice-demo"


def test_process_text_success(client: TestClient, mock_llm_client, sample_text):
    """Test successful text processing."""
    # Setup mock
    app.dependency_overrides[get_llm_client] = lambda: mock_llm_client
    mock_llm_client.process_text.return_value = "Processed: This is a test text"
    
    # Make request
    response = client.post("/process", json={"text": sample_text})
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert data["input_text"] == sample_text
    assert data["output_text"] == "Processed: This is a test text"
    assert "id" in data
    assert "created_at" in data
    
    # Verify LLM client was called
    mock_llm_client.process_text.assert_called_once_with(sample_text)


def test_process_text_llm_error(client: TestClient, mock_llm_client, sample_text):
    """Test text processing with LLM error."""
    # Setup mock to raise exception
    app.dependency_overrides[get_llm_client] = lambda: mock_llm_client
    mock_llm_client.process_text.side_effect = Exception("LLM API error")
    
    # Make request
    response = client.post("/process", json={"text": sample_text})
    
    # Assertions
    assert response.status_code == 500
    data = response.json()
    assert "Error processing text" in data["detail"]


def test_process_text_invalid_input(client: TestClient, mock_llm_client):
    """Test text processing with invalid input."""
    # Setup mock
    app.dependency_overrides[get_llm_client] = lambda: mock_llm_client
    
    # Missing text field
    response = client.post("/process", json={})
    assert response.status_code == 422
    
    # Empty text
    response = client.post("/process", json={"text": ""})
    assert response.status_code == 422


def test_get_documents(client: TestClient, mock_llm_client, sample_text):
    """Test retrieving documents."""
    # Setup mock
    app.dependency_overrides[get_llm_client] = lambda: mock_llm_client
    mock_llm_client.process_text.return_value = "Processed text"
    
    # Create some test documents
    for i in range(3):
        client.post("/process", json={"text": f"Test text {i}"})
    
    # Get documents
    response = client.get("/documents")
    assert response.status_code == 200
    
    data = response.json()
    assert "documents" in data
    assert "total" in data
    assert data["total"] == 3
    assert len(data["documents"]) == 3
    
    # Test pagination
    response = client.get("/documents?skip=1&limit=1")
    assert response.status_code == 200
    data = response.json()
    assert len(data["documents"]) == 1
    assert data["skip"] == 1
    assert data["limit"] == 1


def test_get_documents_empty(client: TestClient, mock_llm_client):
    """Test retrieving documents when database is empty."""
    # Setup mock
    app.dependency_overrides[get_llm_client] = lambda: mock_llm_client
    
    response = client.get("/documents")
    assert response.status_code == 200
    
    data = response.json()
    assert data["total"] == 0
    assert data["documents"] == []
