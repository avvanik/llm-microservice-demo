"""
Pytest configuration and fixtures for the LLM microservice demo.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import AsyncMock

from main import app
from db import Base, get_db, engine as prod_engine
from llm_client import LLMClient


# Test database setup - use in-memory database for better isolation
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    """Override database dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


# Override the database dependency
app.dependency_overrides[get_db] = override_get_db

# Override the production engine with test engine
import db
db.engine = test_engine


@pytest.fixture(scope="function")
def client():
    """Create test client with fresh database for each test."""
    # Drop all tables first to ensure clean state
    Base.metadata.drop_all(bind=test_engine)
    
    # Create tables
    Base.metadata.create_all(bind=test_engine)
    
    # Clear any existing dependency overrides
    app.dependency_overrides.clear()
    
    # Re-add the database override
    app.dependency_overrides[get_db] = override_get_db
    
    # Create test client
    with TestClient(app) as test_client:
        yield test_client
    
    # Clean up
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def mock_llm_client():
    """Mock LLM client for testing."""
    mock_client = AsyncMock(spec=LLMClient)
    mock_client.process_text.return_value = "Mocked LLM response"
    return mock_client


@pytest.fixture
def sample_text():
    """Sample text for testing."""
    return "This is a test text that will be processed by the LLM."
