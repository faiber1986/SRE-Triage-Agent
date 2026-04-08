import pytest
import os
import sys
import chromadb
from chromadb.config import Settings

# 1. Ensure project root is in PYTHONPATH
# This prevents ModuleNotFoundError: No module named 'app'
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

@pytest.fixture(autouse=True)
def env_setup(monkeypatch):
    """
    Fixture that runs automatically before each test.
    Sets up fake environment variables to avoid errors
    and ensure tests don't depend on real credentials.
    """
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-fake-key-for-testing")
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "false") # Disable tracing during tests
    monkeypatch.setenv("LANGCHAIN_PROJECT", "sre-test-suite")

@pytest.fixture
def temp_vector_db():
    """
    Creates an in-memory ChromaDB instance for testing.
    Automatically destroyed after the test finishes.
    """
    # Configuration for in-memory execution (Ephemeral)
    client = chromadb.EphemeralClient()
    
    # Create a test collection (use get_or_create to avoid errors if it exists in the same session)
    collection = client.get_or_create_collection(name="test_runbooks")
    
    # Insert a test runbook (use upsert to avoid duplicate ID errors)
    collection.upsert(
        documents=["Step 1: Restart Redis pod. Step 2: Clear cache."],
        metadatas=[{"service": "cartservice", "severity": "P1"}],
        ids=["rb-001"]
    )
    
    return collection
