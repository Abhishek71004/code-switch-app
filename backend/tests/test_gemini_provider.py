from types import SimpleNamespace

import pytest
from google.genai.errors import APIError

from app.services.gemini_provider import GeminiProvider
from app.services.translation_provider import TranslationProviderError


def api_error(status_code: int, status: str, message: str) -> APIError:
    response = SimpleNamespace(body_segments=[{
        "error": {"code": status_code, "status": status, "message": message},
    }])
    return APIError(status_code, response)


def mock_provider(monkeypatch, error):
    settings = SimpleNamespace(
        gemini_api_key="test-key",
        gemini_model="gemini-test",
        translation_timeout_seconds=1,
    )
    monkeypatch.setattr("app.services.gemini_provider.get_settings", lambda: settings)

    def generate_content(**_kwargs):
        raise error

    monkeypatch.setattr(
        "google.genai.Client",
        lambda **_kwargs: SimpleNamespace(
            models=SimpleNamespace(generate_content=generate_content),
        ),
    )
    return GeminiProvider()


def test_invalid_credentials_return_actionable_error_without_provider_details(monkeypatch):
    provider = mock_provider(
        monkeypatch,
        api_error(403, "PERMISSION_DENIED", "sensitive provider response"),
    )

    with pytest.raises(TranslationProviderError) as error:
        provider.translate("hello", "en", {})

    assert "HTTP 403" in str(error.value)
    assert "backend/.env" in str(error.value)
    assert "sensitive provider response" not in str(error.value)


def test_rate_limit_is_not_retried(monkeypatch):
    error = api_error(429, "RESOURCE_EXHAUSTED", "quota exceeded")
    provider = mock_provider(monkeypatch, error)

    with pytest.raises(TranslationProviderError, match="quota or rate limit"):
        provider.translate("hello", "en", {})


def test_temporary_server_error_retries_then_succeeds(monkeypatch):
    settings = SimpleNamespace(
        gemini_api_key="test-key",
        gemini_model="gemini-test",
        translation_timeout_seconds=1,
    )
    monkeypatch.setattr("app.services.gemini_provider.get_settings", lambda: settings)
    monkeypatch.setattr("app.services.gemini_provider.time.sleep", lambda _seconds: None)
    attempts = 0

    def generate_content(**_kwargs):
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise api_error(503, "UNAVAILABLE", "temporary upstream failure")
        return SimpleNamespace(text="Hello")

    monkeypatch.setattr(
        "google.genai.Client",
        lambda **_kwargs: SimpleNamespace(
            models=SimpleNamespace(generate_content=generate_content),
        ),
    )

    translated = GeminiProvider().translate("नमस्ते", "en", {})

    assert translated == "Hello"
    assert attempts == 3


def test_temporary_server_error_reports_after_retries(monkeypatch):
    error = api_error(503, "UNAVAILABLE", "temporary upstream failure")
    provider = mock_provider(monkeypatch, error)
    monkeypatch.setattr("app.services.gemini_provider.time.sleep", lambda _seconds: None)

    with pytest.raises(TranslationProviderError, match="temporarily unavailable"):
        provider.translate("hello", "en", {})
