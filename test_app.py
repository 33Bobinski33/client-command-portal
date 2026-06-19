import pytest
import responses
import requests
from unittest.mock import patch
from app import load_recent_clients

@pytest.fixture(autouse=True)
def clear_cache():
    """Clear Streamlit cache before each test."""
    load_recent_clients.clear()

@responses.activate
@patch("app.FUB_API_KEY", "mock")
def test_load_recent_clients_success():
    """Test successful API call."""
    mock_people = [{"id": 1, "firstName": "John", "lastName": "Doe"}]
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        json={"people": mock_people},
        status=200
    )

    clients, error = load_recent_clients()

    assert error is None
    assert clients == mock_people
    assert len(responses.calls) == 1

@responses.activate
@patch("app.FUB_API_KEY", "mock")
def test_load_recent_clients_api_error():
    """Test API error response (e.g., unauthorized)."""
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        body="Unauthorized",
        status=401
    )

    clients, error = load_recent_clients()

    assert clients == []
    assert "API Rejected Key" in error
    assert "401" in error
    assert "Unauthorized" in error
    assert len(responses.calls) == 1

@patch("app.requests.get")
@patch("app.FUB_API_KEY", "mock")
def test_load_recent_clients_network_exception(mock_get):
    """Test network connection exception."""
    mock_get.side_effect = requests.exceptions.ConnectionError("Failed to connect")

    clients, error = load_recent_clients()

    assert clients == []
    assert "Network Connection Connection Failed" in error
    assert "Failed to connect" in error
