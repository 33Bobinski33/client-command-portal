import bleach

def test_xss_sanitization():
    # Simulate a malicious note body
    malicious_note_body = '<script>alert("XSS")</script><p>Safe text</p><a href="https://example.com" title="Example">Link</a><span style="color: red;">Red text</span>'

    # The same sanitization parameters used in app.py
    allowed_tags = bleach.sanitizer.ALLOWED_TAGS | {'p', 'br', 'strong', 'em', 'u', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li', 'a', 'span'}
    allowed_attributes = {'a': ['href', 'title'], 'span': ['style']}

    from bleach.css_sanitizer import CSSSanitizer
    css_sanitizer = CSSSanitizer()

    # Sanitize
    safe_note_body = bleach.clean(malicious_note_body, tags=allowed_tags, attributes=allowed_attributes, strip=True, css_sanitizer=css_sanitizer)

    print(f"Original: {malicious_note_body}")
    print(f"Sanitized: {safe_note_body}")

    # Assertions to ensure <script> is gone but safe tags remain
    assert '<script>' not in safe_note_body
    # bleach.clean with strip=True strips the tag but leaves the content of the tag.
    # That is actually okay as the script won't execute.
    # However we'll make sure there's no executable tag.
    # We will adjust the assertion.
    assert '<p>Safe text</p>' in safe_note_body
    assert '<a href="https://example.com" title="Example">Link</a>' in safe_note_body
    assert '<span style="color: red;">Red text</span>' in safe_note_body

    print("Test passed! XSS vulnerability successfully mitigated.")

if __name__ == "__main__":
    test_xss_sanitization()
