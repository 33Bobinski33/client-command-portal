import pytest
import responses
from streamlit.testing.v1 import AppTest

@responses.activate
def test_app_sanitizes_xss():
    # Setup mock data with a malicious note
    mock_people = {
        "people": [
            {
                "id": 1,
                "firstName": "John",
                "lastName": "Doe",
                "stage": "Lead",
                "background": "Some background",
                "emails": [{"value": "john.doe@example.com"}],
                "phones": [{"value": "123-456-7890"}]
            }
        ]
    }

    mock_notes = {
        "notes": [
            {
                "id": 101,
                "created": "2023-10-01T12:00:00Z",
                "createdByName": "Hacker",
                "body": '<script>alert("XSS")</script><div style="color: red;">Malicious Note</div>'
            }
        ]
    }

    # Mock Follow Up Boss API requests
    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/people",
        json=mock_people,
        status=200
    )

    responses.add(
        responses.GET,
        "https://api.followupboss.com/v1/notes",
        json=mock_notes,
        status=200
    )

    # Run the Streamlit app test
    at = AppTest.from_file('app.py')
    at.secrets['FUB_API_KEY'] = 'mock_fub_key'
    at.secrets['ASANA_API_KEY'] = 'mock_asana_key'
    at.run()

    # Verify that the malicious script tag has been escaped or removed.
    # The AppTest wrapper exposes st.markdown nodes. We can check their properties.
    markdown_nodes = at.markdown
    found_note = False
    for node in markdown_nodes:
        # Looking for the node that should contain our note body
        if "Malicious Note" in node.value:
            found_note = True
            # Bleach removes <script> and replaces <script>alert("XSS")</script>
            # by default it escapes them, wait, default bleach.clean escapes unallowed tags
            # Let's verify <script> is not present literally as an executable tag,
            # but it might be escaped as &lt;script&gt;
            assert "<script>" not in node.value, "Executable <script> tag found!"
            assert "alert(\"XSS\")" in node.value or "alert(&#34;XSS&#34;)" in node.value or "alert('XSS')" in node.value, "Content was lost completely"

    assert found_note, "The note containing malicious HTML was not rendered at all."
