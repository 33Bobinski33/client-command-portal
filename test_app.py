import pytest
import requests
from streamlit.testing.v1 import AppTest
import responses
import streamlit as st

@responses.activate
def test_load_recent_clients_success():
    st.cache_data.clear()
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        json={
            "people": [
                {
                    "id": 1,
                    "firstName": "John",
                    "lastName": "Doe",
                    "stage": "Lead",
                    "emails": [{"value": "john@example.com"}],
                    "phones": [{"value": "555-1234"}],
                    "background": "Testing background"
                }
            ]
        },
        status=200
    )
    # App.py also calls /v1/notes
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/notes",
        json={"notes": []},
        status=200
    )

    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'mock_fub_key'
    at.secrets['ASANA_API_KEY'] = 'mock_asana_key'
    at.run()

    assert not at.exception

    # Check that client was rendered
    assert any("Client File:" in md.value and "John Doe" in md.value for md in at.markdown)
    assert any("Primary Email" in md.value and "john@example.com" in md.value for md in at.markdown)
    assert any("Primary Phone" in md.value and "555-1234" in md.value for md in at.markdown)

@responses.activate
def test_load_recent_clients_api_error():
    st.cache_data.clear()
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        body="Unauthorized",
        status=401
    )

    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'mock_fub_key'
    at.secrets['ASANA_API_KEY'] = 'mock_asana_key'
    at.run()

    assert not at.exception

    # Should stop execution due to error_msg returned by load_recent_clients
    assert any("API Rejected Key" in err.value and "401" in err.value for err in at.error)

@responses.activate
def test_load_recent_clients_network_error():
    st.cache_data.clear()
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        body=requests.exceptions.ConnectionError("Network Connection Failed")
    )

    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'mock_fub_key'
    at.secrets['ASANA_API_KEY'] = 'mock_asana_key'
    at.run()

    assert not at.exception

    # Should stop execution due to network error returned by load_recent_clients
    assert any("Network Connection Connection Failed" in err.value for err in at.error)
