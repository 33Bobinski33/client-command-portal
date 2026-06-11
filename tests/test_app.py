import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from unittest.mock import patch
import requests
import streamlit as st

@patch.dict(os.environ, {"STREAMLIT_SECRETS_FUB_API_KEY": "test", "STREAMLIT_SECRETS_ASANA_API_KEY": "test"})
def test_load_client_notes_exception():
    with patch("streamlit.secrets", {"FUB_API_KEY": "test", "ASANA_API_KEY": "test"}):
        import app

        with patch("requests.get") as mock_get:
            mock_get.side_effect = requests.exceptions.RequestException("Mocked network error")

            app.load_client_notes.clear()
            result = app.load_client_notes(123)

            assert result == []
            mock_get.assert_called_once()
