"""Pytest fixtures for testing the DeepEval Web backend."""

import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from fastapi.testclient import TestClient

from backend.app.database import Base, get_db
from backend.app.main import app


# Use an in-memory SQLite database for tests
TEST_DATABASE_URL = "sqlite:///file:test?mode=memory&cache=shared&uri=true"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """
    Create a fresh database session for each test.
    Tables are created before and dropped after each test to ensure isolation.
    """
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """
    Create a FastAPI test client that uses the test database session
    instead of the production one.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass  # Session cleanup handled by db_session fixture

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    # Clean up dependency overrides
    app.dependency_overrides.clear()


@pytest.fixture
def sample_config_data():
    """Return sample data for creating an LLM config."""
    return {
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test-key-12345",
        "base_url": None,
        "is_default": False,
    }


@pytest.fixture
def sample_default_config_data():
    """Return sample data for creating a default LLM config."""
    return {
        "provider": "openai",
        "model_name": "gpt-4o-mini",
        "api_key": "sk-default-key",
        "base_url": None,
        "is_default": True,
    }


@pytest.fixture
def sample_ollama_config_data():
    """Return sample data for an Ollama config (no API key)."""
    return {
        "provider": "ollama",
        "model_name": "llama3",
        "api_key": None,
        "base_url": "http://localhost:11434",
        "is_default": False,
    }