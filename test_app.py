import pytest
from streamlit.testing.v1 import AppTest
import responses
import streamlit as st

@responses.activate
def test_app_success():
    st.cache_data.clear()
    at = AppTest.from_file("app.py")
    at.secrets['FUB_API_KEY'] = 'mock_fub_key'
    at.secrets['ASANA_API_KEY'] = 'mock_asana_key'

    people_url = "https://api.followupboss.com/v1/people"
    responses.add(
        responses.GET,
        people_url,
        json={
            "people": [
                {
                    "id": 1,
                    "firstName": "John",
                    "lastName": "Doe",
                    "background": "Testing background",
                    "stage": "lead",
                    "emails": [{"value": "john@example.com"}],
                    "phones": [{"value": "123-456-7890"}]
                }
            ]
        },
        status=200
    )

    notes_url = "https://api.followupboss.com/v1/notes"
    responses.add(
        responses.GET,
        notes_url,
        json={
            "notes": [
                {
                    "created": "2023-10-27T10:00:00Z",
                    "createdByName": "Agent",
                    "body": "Test note"
                }
            ]
        },
        status=200
    )

    at.run()
    assert not at.exception

    # Verify elements are rendered
    assert at.title[0].value == "💼 Client Command Portal"
    assert at.markdown[0].value == "---"
    assert at.sidebar.selectbox[0].options == ["John Doe"]
    assert at.markdown[1].value == "## 👤 Client File: **John Doe**"

    # Check metrics and other client details
    assert at.metric[0].label == "Pipeline Stage"
    assert at.metric[0].value == "Lead"

    assert at.expander[0].label == "📆 2023-10-27 | Logged by: Agent"

@responses.activate
def test_app_failure_auth():
    st.cache_data.clear()
    at = AppTest.from_file("app.py")
    at.secrets['FUB_API_KEY'] = 'mock_fub_key'
    at.secrets['ASANA_API_KEY'] = 'mock_asana_key'

    people_url = "https://api.followupboss.com/v1/people"
    responses.add(responses.GET, people_url, status=401, body="Unauthorized")

    at.run()
    assert not at.exception
    assert at.error
    assert "Diagnostic Error Information" in at.error[0].value
    assert "Status Code: 401" in at.error[0].value

@responses.activate
def test_app_success_empty_clients():
    st.cache_data.clear()
    at = AppTest.from_file("app.py")
    at.secrets['FUB_API_KEY'] = 'mock_fub_key'
    at.secrets['ASANA_API_KEY'] = 'mock_asana_key'

    people_url = "https://api.followupboss.com/v1/people"
    responses.add(responses.GET, people_url, json={"people": []}, status=200)

    at.run()
    assert not at.exception
    assert at.error
    assert "No data returned from CRM." in at.error[0].value

@responses.activate
def test_app_no_fub_key():
    st.cache_data.clear()
    at = AppTest.from_file("app.py")
    at.secrets['ASANA_API_KEY'] = 'mock_asana_key'

    at.run()
    assert not at.exception
    assert at.error
    assert "FUB_API_KEY is missing completely from Streamlit Secrets" in at.error[0].value

@responses.activate
def test_app_no_asana_key():
    st.cache_data.clear()
    at = AppTest.from_file("app.py")
    at.secrets['FUB_API_KEY'] = 'mock_fub_key'

    people_url = "https://api.followupboss.com/v1/people"
    responses.add(responses.GET, people_url, json={"people": [{"id": 1, "firstName": "John", "lastName": "Doe"}]}, status=200)

    notes_url = "https://api.followupboss.com/v1/notes"
    responses.add(responses.GET, notes_url, json={"notes": []}, status=200)

    at.run()
    assert not at.exception
    assert at.warning
    assert "ASANA_API_KEY is missing from secrets. Running in sandbox mode." in at.warning[0].value

@responses.activate
def test_app_notes_exception():
    st.cache_data.clear()
    at = AppTest.from_file("app.py")
    at.secrets['FUB_API_KEY'] = 'mock_fub_key'
    at.secrets['ASANA_API_KEY'] = 'mock_asana_key'

    people_url = "https://api.followupboss.com/v1/people"
    responses.add(responses.GET, people_url, json={"people": [{"id": 1, "firstName": "John", "lastName": "Doe"}]}, status=200)

    # Force a network error on the notes call
    notes_url = "https://api.followupboss.com/v1/notes"
    responses.add(responses.GET, notes_url, body=Exception("Connection Error"))

    at.run()
    assert not at.exception
    assert at.error
    assert "Unable to load live interaction timeline." in at.error[0].value
