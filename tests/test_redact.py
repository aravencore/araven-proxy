from araven_proxy.redact import REDACTED, body_preview, redact_headers, redact_text, redact_url


def test_redacts_sensitive_query_values() -> None:
    result = redact_url(
        "https://video.test/enc/a.ts?pt=secret&X-Amz-Signature=signed&safe=yes"
    )
    assert "secret" not in result
    assert "signed" not in result
    assert "safe=yes" in result
    assert REDACTED in result


def test_redacts_headers_and_body() -> None:
    headers = redact_headers({"Authorization": "Bearer secret", "Accept": "application/json"})
    assert headers["Authorization"] == REDACTED
    assert headers["Accept"] == "application/json"
    assert "abc" not in redact_text('{"password":"abc"}')
    manifest_url = "segment.ts?X-Amz-Signature=signed&pt=playback"
    redacted = redact_text(manifest_url)
    assert "signed" not in redacted
    assert "playback" not in redacted


def test_binary_preview_is_opt_in_and_bounded() -> None:
    assert body_preview(b"\x47\x00\x01", "video/mp2t") is None
    preview = body_preview(b"\x47\x00\x01", "video/mp2t", include_binary=True)
    assert preview is not None
    assert "3 of 3 bytes" in preview
    assert "RwAB" in preview
    assert body_preview(b"#EXTM3U", "application/vnd.apple.mpegurl") == "#EXTM3U"
