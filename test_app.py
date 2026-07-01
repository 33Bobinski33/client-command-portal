import pytest
import responses
from streamlit.testing.v1 import AppTest
import streamlit as st

@responses.activate
def test_load_recent_clients_non_200():
    st.cache_data.clear()

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        json={"error": "Unauthorized"},
        status=401
    )

    at = AppTest.from_file("app.py")
    at.secrets["FUB_API_KEY"] = "mock_fub_key"
    at.secrets["ASANA_API_KEY"] = "mock_asana_key"

    at.run()

    assert at.error
    assert "API Rejected Key (Status Code: 401)" in at.error[0].value
