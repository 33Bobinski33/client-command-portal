import pytest
import requests
import responses
from streamlit.testing.v1 import AppTest
import streamlit as st

@responses.activate
def test_app_timeout_handling():
    # Test that the application correctly handles a network timeout error

    # Mocking the Streamlit secrets
    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'test_fub_key'
    at.secrets['ASANA_API_KEY'] = 'test_asana_key'

    # Mock the /v1/people endpoint to simulate a timeout
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        body=requests.exceptions.Timeout("Connection timed out"),
    )

    # Clear cache before testing to ensure function runs
    st.cache_data.clear()

    # Run the Streamlit app
    at.run()

    # Verify that the diagnostic error block shows the connection failed error
    assert at.error
    error_message_found = False
    for error in at.error:
        if "Network Connection Connection Failed: Connection timed out" in error.value:
            error_message_found = True
            break

    assert error_message_found, "The app did not handle the timeout properly in load_recent_clients."

@responses.activate
def test_notes_timeout_handling():
    # Test that the notes fetching correctly handles a timeout error

    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'test_fub_key'
    at.secrets['ASANA_API_KEY'] = 'test_asana_key'

    # Mock the /v1/people endpoint to return a valid client
    mock_people_response = {
        "people": [
            {
                "id": 1,
                "firstName": "John",
                "lastName": "Doe",
                "stage": "Lead",
                "emails": [{"value": "john.doe@example.com"}],
                "phones": [{"value": "555-1234"}]
            }
        ]
    }

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        json=mock_people_response,
        status=200
    )

    # Mock the /v1/notes endpoint to simulate a timeout
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/notes",
        body=requests.exceptions.Timeout("Notes connection timed out"),
    )

    # Clear cache before testing to ensure function runs
    st.cache_data.clear()

    # Run the Streamlit app
    at.run()

    # Verify that the specific error message for network timeout when fetching notes is displayed
    assert at.error
    error_message_found = False
    for error in at.error:
        if "Network error loading live interaction timeline: Notes connection timed out" in error.value:
            error_message_found = True
            break

    assert error_message_found, "The app did not display the correct network error for note loading."
