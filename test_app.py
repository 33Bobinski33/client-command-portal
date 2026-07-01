import pytest
import responses
from streamlit.testing.v1 import AppTest
import streamlit as st

@pytest.fixture(autouse=True)
def clear_caches():
    st.cache_data.clear()

@responses.activate
def test_xss_sanitization():
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        json={"people": [{"id": 123, "firstName": "John", "lastName": "Doe"}]},
        status=200
    )

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/notes",
        json={"notes": [{"created": "2023-01-01T00:00:00Z", "createdByName": "Admin", "body": "<script>alert('XSS')</script><p style=\"color: red;\">Test Note</p>"}]},
        status=200
    )

    at = AppTest.from_file("app.py")
    at.secrets["FUB_API_KEY"] = "mock_key"
    at.run()

    assert not at.exception

    # Check if the text rendered includes the script tag stripped
    found = False
    for markdown in at.markdown:
        if "Test Note" in markdown.value:
            found = True
            assert "<script>" not in markdown.value
            assert "&lt;script&gt;" in markdown.value
            assert "style=\"color: red;\"" in markdown.value

    assert found, "The sanitized markdown was not found in the rendered output"
