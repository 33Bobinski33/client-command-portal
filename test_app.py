import pytest
from streamlit.testing.v1 import AppTest
import requests
import streamlit as st

def test_load_recent_clients_network_failure(mocker):
    # Clear cache before running to avoid persistence from other tests
    st.cache_data.clear()

    # Mock requests.get to raise a RequestException simulating network failure
    mocker.patch('requests.get', side_effect=requests.exceptions.RequestException("Mocked network error"))

    # Initialize the AppTest for app.py
    at = AppTest.from_file("app.py")

    # Mock secrets required by app.py
    at.secrets["FUB_API_KEY"] = "mock_key"
    at.secrets["ASANA_API_KEY"] = "mock_asana"

    # Run the application
    at.run()

    # Assert that there are no unhandled exceptions in the app execution
    assert not at.exception

    # Assert that the network failure error is displayed
    # app.py code:
    # except Exception as e:
    #     return [], f"Network Connection Connection Failed: {str(e)}"
    # and then:
    # if error_msg:
    #     st.error(f"🔍 Diagnostic Error Information:\n\n{error_msg}")

    expected_error_message = "Network Connection Connection Failed: Mocked network error"

    found_error = False
    for el in at.error:
        if expected_error_message in el.value:
            found_error = True
            break

    assert found_error, "Network failure error message not found in the app output."
