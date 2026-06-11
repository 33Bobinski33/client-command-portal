import pytest
import responses
from unittest.mock import patch, MagicMock
import requests
import streamlit as st

# Mock secrets to allow app import
with patch.object(st, 'secrets', {"FUB_API_KEY": "test_fub_key", "ASANA_API_KEY": "test_asana_key"}):
    from app import load_client_notes

@responses.activate
def test_load_client_notes_success():
    person_id = 123
    mock_url = "https://api.followupboss.com/v1/notes"

    mock_response_data = {
        "notes": [
            {"id": 1, "body": "Test Note 1", "created": "2023-10-27T10:00:00Z", "createdByName": "Test User"},
            {"id": 2, "body": "Test Note 2", "created": "2023-10-26T14:30:00Z", "createdByName": "Another User"}
        ]
    }

    responses.add(
        responses.GET,
        mock_url,
        json=mock_response_data,
        status=200,
        match=[
            responses.matchers.query_param_matcher({
                "personId": str(person_id),
                "limit": "30",
                "sort": "created DESC"
            })
        ]
    )

    with patch('app.FUB_API_KEY', 'test_fub_key'):
        notes = load_client_notes(person_id)

    assert len(notes) == 2
    assert notes[0]["body"] == "Test Note 1"
    assert notes[1]["body"] == "Test Note 2"

@responses.activate
def test_load_client_notes_failure():
    person_id = 456
    mock_url = "https://api.followupboss.com/v1/notes"

    responses.add(
        responses.GET,
        mock_url,
        json={"error": "Not Found"},
        status=404,
        match=[
            responses.matchers.query_param_matcher({
                "personId": str(person_id),
                "limit": "30",
                "sort": "created DESC"
            })
        ]
    )

    with patch('app.FUB_API_KEY', 'test_fub_key'):
        notes = load_client_notes(person_id)

    assert notes == []

def test_load_client_notes_exception():
    person_id = 789

    with patch('app.requests.get') as mock_get:
        mock_get.side_effect = requests.exceptions.RequestException("API is down")

        with patch('app.FUB_API_KEY', 'test_fub_key'):
            notes = load_client_notes(person_id)

        assert notes == []
