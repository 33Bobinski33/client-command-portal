import pytest
import responses
import requests
from streamlit.testing.v1 import AppTest

# The test will mock module-level secrets by writing them, but we should not
# overwrite the actual `.streamlit/secrets.toml`. However, to prevent `StreamlitSecretNotFoundError`
# when `AppTest.from_file('app.py')` is called, we will mock Streamlit secrets.
# AppTest has a built-in mechanism. We just need to mock the `st.secrets` directly
# if there is an issue. Wait, AppTest doesn't let us mock module-level secrets easily
# if `app.py` has bare `st.secrets` access at the top level, which it does.
# A safe way is to mock the `secrets.toml` only if it DOES NOT exist.
# But even better, we can mock `streamlit.runtime.secrets.Secrets` or just create a temporary directory
# and set the STREAMLIT_SECRETS_FILE environment variable, or something similar.
# Wait, Streamlit's secrets parse logic respects paths in config. But easier:
# we can mock the `st.secrets` dictionary or just create the `.streamlit/secrets.toml`
# only if it doesn't exist, and remove it only if we created it.

import os

@pytest.fixture(autouse=True, scope="session")
def setup_secrets():
    # Only create mock secrets if `.streamlit/secrets.toml` doesn't already exist.
    # We must not destroy developer environments.
    created_dir = False
    created_file = False

    if not os.path.exists(".streamlit"):
        os.makedirs(".streamlit", exist_ok=True)
        created_dir = True

    if not os.path.exists(".streamlit/secrets.toml"):
        with open(".streamlit/secrets.toml", "w") as f:
            f.write('FUB_API_KEY = "mock"\n')
            f.write('ASANA_API_KEY = "mock"\n')
        created_file = True

    yield

    # Cleanup mock secrets.toml ONLY if we created it.
    if created_file:
        os.remove(".streamlit/secrets.toml")
    if created_dir:
        # only remove dir if it's empty
        try:
            os.rmdir(".streamlit")
        except OSError:
            pass

@responses.activate
def test_load_recent_clients_network_error():
    # Setup AppTest
    at = AppTest.from_file('app.py')

    # Mock Secrets
    at.secrets['FUB_API_KEY'] = 'fake_key'
    at.secrets['ASANA_API_KEY'] = 'fake_key'

    # Mock the requests.get to raise an exception
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        body=requests.exceptions.ConnectionError("Connection Failed"),
    )

    # Run the app
    at.run()

    # Check if there is an unhandled exception
    assert not at.exception

    # Check if the error message is displayed using st.error
    error_found = False
    for element in at.error:
        if "Network Connection Connection Failed: Connection Failed" in element.value:
            error_found = True
            break

    assert error_found
