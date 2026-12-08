import pytest

from integrations.hasdata_mcp.client import (
    HasDataAuthError,
    HasDataCreditsError,
    HasDataError,
    HasDataMCPClient,
    HasDataRateLimitError,
    HasDataUnavailableError,
    ToolResult,
    classify_error,
    parse_text,
)


def test_classifies_the_error_text_hasdata_actually_returned():
    # Verbatim shape of the live response seen on 2026-12-08.
    err = classify_error('HasData API error: 401 Unauthorized — {"message":"Invalid api key"}')
    assert isinstance(err, HasDataAuthError)
    assert err.status == 401 and not err.retryable


@pytest.mark.parametrize(
    ("text", "cls", "retryable"),
    [
        ("HasData API error: 403 Forbidden", HasDataAuthError, False),
        ("HasData API error: 402 Payment Required", HasDataCreditsError, False),
        ("HasData API error: 429 Too Many Requests", HasDataRateLimitError, True),
        ("HasData API error: 503 Service Unavailable", HasDataUnavailableError, True),
        ("HasData API error: 400 Bad Request", HasDataError, False),
        ("something unexpected", HasDataError, False),
    ],
)
def test_classify_error(text, cls, retryable):
    err = classify_error(text)
    assert type(err) is cls
    assert err.retryable is retryable


def test_error_field_and_json_parsing():
    assert parse_text('{"a": 1}') == {"a": 1}
    assert parse_text("not json") is None
    assert ToolResult("t", {}, {"error": "private account"}, "").error_field == "private account"
    assert ToolResult("t", {}, {"reels": []}, "").error_field is None
    assert ToolResult("t", {}, ["x"], "").error_field is None


def test_client_refuses_empty_key():
    with pytest.raises(HasDataAuthError):
        HasDataMCPClient("https://example.invalid/mcp", "")
