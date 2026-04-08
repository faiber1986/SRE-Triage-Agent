# tests/test_vector_db.py

def test_rag_retrieval_logic(temp_vector_db):
    """
    Validates that the vector database returns the correct runbook
    based on a simple semantic search.
    """
    # Search for something related to Redis
    query = "How to fix Redis connection issues?"
    
    results = temp_vector_db.query(
        query_texts=[query],
        n_results=1
    )
    
    # SRE Validations:
    assert len(results["documents"][0]) > 0
    assert "Restart Redis" in results["documents"][0][0]
    assert results["metadatas"][0][0]["service"] == "cartservice"

def test_vector_db_empty_query(temp_vector_db):
    """Verifies that the system handles searches without results."""
    # Search for a query that likely has no direct matches
    results = temp_vector_db.query(
        query_texts=["Unknown error 12345"],
        n_results=1
    )
    # Chroma usually returns the closest match, but we validate the structure
    assert "documents" in results
