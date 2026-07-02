import pytest
from streamlit.testing.v1 import AppTest
import streamlit as st
import responses

def test_missing_fub_api_key():
    at = AppTest.from_file('app.py')
    at.secrets['MOCK'] = 'true'
    at.run()
    assert "FUB_API_KEY is missing completely from Streamlit Secrets." in at.error[0].value

def test_sandbox_mode():
    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'test_key'
    at.run()
    assert "ASANA_API_KEY is missing from secrets. Running in sandbox mode." in at.warning[0].value

@responses.activate
def test_load_recent_clients_success():
    import streamlit as st
    st.cache_data.clear()

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        json={"people": [{"id": 1, "firstName": "John", "lastName": "Doe"}]},
        status=200
    )
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/notes",
        json={"notes": [{"body": "A note", "created": "2023-10-27T10:00:00Z"}]},
        status=200
    )
    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'test_key'
    at.run()
    assert not at.error

@responses.activate
def test_network_connection_failed():
    import streamlit as st
    st.cache_data.clear()

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        body=Exception("Connection refused")
    )
    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'test_key'
    at.run()
    assert "Diagnostic Error Information" in at.error[0].value
    assert "Network Connection Connection Failed: Connection refused" in at.error[0].value

@responses.activate
def test_api_rejected_key():
    import streamlit as st
    st.cache_data.clear()

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        body="Unauthorized",
        status=401
    )
    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'test_key'
    at.run()
    assert "Diagnostic Error Information" in at.error[0].value
    assert "API Rejected Key" in at.error[0].value
    assert "Status Code: 401" in at.error[0].value
