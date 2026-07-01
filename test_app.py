import pytest
import requests
import responses
from streamlit.testing.v1 import AppTest
import streamlit as st

@pytest.fixture(autouse=True)
def clear_streamlit_cache():
    # As noted in memory, clearing cache_data prevents mocked responses from persisting across tests
    import streamlit as st
    st.cache_data.clear()

@pytest.fixture(autouse=True)
def mock_secrets(monkeypatch):
    monkeypatch.setattr("streamlit.secrets", {"FUB_API_KEY": "test_fub_key", "ASANA_API_KEY": "test_asana_key"})

@responses.activate
def test_load_recent_clients_timeout():
    # Use specific params to avoid caching interference
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        body=requests.exceptions.Timeout("Connection timed out"),
    )

    at = AppTest.from_file("app.py")
    at.secrets["FUB_API_KEY"] = "test_fub_key"
    at.secrets["ASANA_API_KEY"] = "test_asana_key"
    at.run()

    assert at.error
    error_msg = at.error[0].value
    assert "Network Request Failed: Connection timed out" in error_msg

@responses.activate
def test_notes_timeline_timeout():
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        json={
            "people": [
                {
                    "id": 123,
                    "firstName": "John",
                    "lastName": "Doe",
                    "stage": "Lead",
                    "emails": [{"value": "john.doe@example.com"}],
                    "phones": [{"value": "555-1234"}],
                    "background": "Test background",
                }
            ]
        },
        status=200,
    )
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/notes",
        body=requests.exceptions.Timeout("Notes timed out"),
    )

    at = AppTest.from_file("app.py")
    at.secrets["FUB_API_KEY"] = "test_fub_key"
    at.secrets["ASANA_API_KEY"] = "test_asana_key"
    at.run()

    assert not at.exception

    # Assert that the error message is rendered in an error box
    error_found = False
    for el in at.error:
        if "Network error loading live interaction timeline: Notes timed out" in el.value:
            error_found = True
            break

    assert error_found, "Expected network error for notes timeline was not found in the app output"
