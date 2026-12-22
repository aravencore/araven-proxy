from araven_proxy.curl import to_curl


def test_curl_includes_method_url_headers_and_body() -> None:
    command = to_curl(
        {
            "method": "POST",
            "url": "https://example.test/login",
            "request": {
                "headers": {"Authorization": "Bearer demo", "Content-Type": "application/json"},
                "body": '{"user":"a"}',
            },
        }
    )
    assert "curl -s -x http://127.0.0.1:8888 -X POST" in command
    assert "https://example.test/login" in command
    assert "Authorization: Bearer demo" in command
    assert '{"user":"a"}' in command
