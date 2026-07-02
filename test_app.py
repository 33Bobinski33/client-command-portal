import pytest
import requests
import responses
import streamlit as st
from streamlit.testing.v1 import AppTest

# Sample client list data for mocking Follow Up Boss /v1/people API
MOCK_PEOPLE_RESPONSE = {
    "people": [
        {
            "id": 123,
            "firstName": "John",
            "lastName": "Doe",
            "stage": "Lead",
            "background": "Some background info",
            "emails": [{"value": "john.doe@example.com"}],
            "phones": [{"value": "123-456-7890"}]
        }
    ]
}

@pytest.fixture
def mock_fub_api():
    with responses.RequestsMock() as rsps:
        # Mock the initial people fetch request to allow the app to load
        rsps.add(
            responses.GET,
            "https://api.followupboss.com/v1/people",
            json=MOCK_PEOPLE_RESPONSE,
            status=200
        )
        yield rsps

def test_notes_api_request_exception(mock_fub_api):
    # Mock the notes request to raise a RequestException
    mock_fub_api.add(
        responses.GET,
        "https://api.followupboss.com/v1/notes",
        body=requests.exceptions.RequestException("Network error")
    )

    st.cache_data.clear()

    at = AppTest.from_file("app.py")

    # Mock secrets to bypass missing secret check
    at.secrets["FUB_API_KEY"] = "mock_fub_key"
    at.secrets["ASANA_API_KEY"] = "mock_asana_key"

    at.run()

    # Verify the error message for RequestException is displayed
    assert not at.exception
    assert any("Network error while loading live interaction timeline." in err.value for err in at.error)

def test_notes_api_general_exception(mock_fub_api):
    # Mock the notes request to raise a general Exception
    mock_fub_api.add(
        responses.GET,
        "https://api.followupboss.com/v1/notes",
        body=Exception("General unexpected error")
    )

    st.cache_data.clear()

    at = AppTest.from_file("app.py")

    at.secrets["FUB_API_KEY"] = "mock_fub_key"
    at.secrets["ASANA_API_KEY"] = "mock_asana_key"

    at.run()

    # Verify the fallback error message is displayed
    assert not at.exception
    assert any("Unexpected error while loading live interaction timeline." in err.value for err in at.error)
