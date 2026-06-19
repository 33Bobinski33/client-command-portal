import pytest
import responses
from streamlit.testing.v1 import AppTest
import app

@responses.activate
def test_app_loads():
    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'mock'
    at.secrets['ASANA_API_KEY'] = 'mock'

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        json={"people": [{"id": 1, "firstName": "Test", "lastName": "User"}]},
        status=200
    )

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/notes",
        json={"notes": [{"body": "Test Note", "created": "2024-01-01T12:00:00Z"}]},
        status=200
    )

    at.run()
    assert not at.exception

@responses.activate
def test_notes_retrieval_failure_error_path():
    import requests
    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'mock'
    at.secrets['ASANA_API_KEY'] = 'mock'

    # Ensure cache is cleared
    import app
    app.load_recent_clients.clear()

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        json={"people": [{"id": 1, "firstName": "Test", "lastName": "User"}]},
        status=200
    )

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/notes",
        body=requests.exceptions.ConnectionError("Network Error")
    )

    at.run()
    assert not at.exception

    error_found = False
    for e in at.error:
        if "Unable to load live interaction timeline." in e.value:
            error_found = True
            break
    assert error_found
