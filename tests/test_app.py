import sys
import os
import pytest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Mock streamlit before importing app to handle Streamlit execution in bare mode
with patch('streamlit.secrets', {"FUB_API_KEY": "test_fub_key", "ASANA_API_KEY": "test_asana_key"}), \
     patch('streamlit.sidebar.text_input', return_value=""), \
     patch('streamlit.set_page_config'), patch('streamlit.title'), patch('streamlit.write'), \
     patch('streamlit.sidebar'), patch('streamlit.error'), patch('streamlit.stop'), \
     patch('streamlit.columns'), patch('streamlit.metric'), patch('streamlit.spinner'), \
     patch('streamlit.expander'), patch('streamlit.markdown'), patch('streamlit.warning'), \
     patch('streamlit.info'), patch('streamlit.success'), patch('streamlit.subheader'), \
     patch('streamlit.cache_data', lambda ttl=None: lambda f: f):

    # We don't want Streamlit executing logic from the main script body
    # We just want to import the functions
    import app

def test_lookup_clients_success(mocker):
    mock_get = mocker.patch("requests.get")
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"people": [{"id": 1, "firstName": "John"}]}
    mock_get.return_value = mock_response

    result = app.lookup_clients("John")
    assert result == [{"id": 1, "firstName": "John"}]

    mock_get.assert_called_once_with(
        "https://api.followupboss.com/v1/people",
        auth=("test_fub_key", ""),
        params={"limit": 50, "sort": "updated", "q": "John"}
    )

def test_lookup_clients_empty_query(mocker):
    mock_get = mocker.patch("requests.get")
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"people": [{"id": 2, "firstName": "Jane"}]}
    mock_get.return_value = mock_response

    result = app.lookup_clients("")
    assert result == [{"id": 2, "firstName": "Jane"}]

    # name param should not be included if query is empty
    mock_get.assert_called_once_with(
        "https://api.followupboss.com/v1/people",
        auth=("test_fub_key", ""),
        params={"limit": 50, "sort": "updated"}
    )

def test_lookup_clients_error_status(mocker):
    mock_get = mocker.patch("requests.get")
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response

    result = app.lookup_clients("Nobody")
    assert result == []

def test_lookup_clients_exception(mocker):
    mock_get = mocker.patch("requests.get", side_effect=Exception("Network error"))

    result = app.lookup_clients("Error")
    assert result == []
