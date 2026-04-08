import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.api.main import app

client = TestClient(app)

# 1. Health Check (Base Requirement #1)
def test_health_check():
    """Verify the API is up and running."""
    response = client.get("/docs")
    assert response.status_code == 200

# 2. Triage Flow Test (Requirements #2, #3, #4 with Mocks)
@patch("app.api.main.app_graph.invoke")
def test_process_alert_flow(mock_invoke):
    """
    Simulate the complete agent flow.
    Mock graph execution to avoid calling OpenRouter.
    """
    # Configure simulated agent response
    mock_invoke.return_value = {
        "messages": [
            MagicMock(content="Analysis complete: INC-1024 created and Slack notified.")
        ]
    }
    
    payload = {
        "incident_id": "INC-UNIT-01",
        "source": "Datadog",
        "severity": "P1",
        "message": "Critical DB Timeout in cartservice",
        "image_data": None
    }
    
    response = client.post("/api/v1/webhooks/alerts", json=payload)
    
    assert response.status_code == 200
    assert "Analysis complete" in response.json()["triage_diagnosis"]
    mock_invoke.assert_called_once()

# 3. Schema Validation Test (Security/Guardrails)
def test_alert_invalid_payload():
    """Verify that the API rejects malformed data (Security requirement)."""
    # Send payload without mandatory 'incident_id' field
    payload = {"source": "Datadog", "message": "Missing fields"}
    response = client.post("/api/v1/webhooks/alerts", json=payload)
    assert response.status_code == 422  # Unprocessable Entity

# 4. Resolution Notification Test (Requirement #5)
def test_resolution_notification_success():
    """Verify the reporter notification logic."""
    payload = {
        "ticket_id": "INC-999",
        "reporter_email": "sre@example.com",
        "resolution_notes": "Scale applied successfully."
    }
    response = client.post("/api/v1/webhooks/ticket-resolution", json=payload)
    assert response.status_code == 200
    assert response.json()["action"] == "Reporter notified via email"

# 5. Multimodal Analysis Test (Extra step)
@patch("app.api.main.app_graph.invoke")
def test_multimodal_payload_acceptance(mock_invoke):
    """Verify the API accepts base64 image data correctly."""
    mock_invoke.return_value = {"messages": [MagicMock(content="Image analyzed")]}
    
    payload = {
        "incident_id": "INC-IMG-01",
        "source": "Manual",
        "severity": "P2",
        "message": "Check this screenshot",
        "image_data": "iVBORw0KGgoAAAANSUhEUGAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==" # Base64 transparent pixel
    }
    response = client.post("/api/v1/webhooks/alerts", json=payload)
    assert response.status_code == 200
