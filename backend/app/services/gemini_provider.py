import time
import logging

from app.core.config import get_settings
from app.services.translation_provider import TranslationProvider, TranslationProviderError

logger = logging.getLogger(__name__)


class GeminiProvider(TranslationProvider):
    def __init__(self):
        self.settings = get_settings()
        self.name = "gemini"

    def translate(self, text: str, target_language: str, language_context: dict) -> str:
        if not self.settings.gemini_api_key:
            raise TranslationProviderError("Gemini API key is not configured")

        try:
            from google import genai
            from google.genai import types

            client = genai.Client(
                api_key=self.settings.gemini_api_key,
                http_options=types.HttpOptions(
                    timeout=max(1, int(self.settings.translation_timeout_seconds * 1000))
                ),
            )
        except ImportError as exc:
            raise TranslationProviderError("Gemini SDK is not installed") from exc
        except Exception as exc:
            raise TranslationProviderError("Could not initialize the Gemini provider") from exc

        target_names = {"en": "English", "hi": "Hindi", "bn": "Bengali"}
        prompt = (
            f"Translate the following text naturally into {target_names[target_language]}.\n"
            "Preserve names, numbers, entities, meaning, and informal tone. "
            "Understand Romanized Hindi and Romanized Bengali. "
            "Return only the translated text, with no explanation, quote marks, or extra content.\n"
            f"Detected language metadata: {language_context}\n"
            f"Text to translate:\n{text}"
        )

        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                response = client.models.generate_content(
                    model=self.settings.gemini_model,
                    contents=prompt,
                )
                translated = getattr(response, "text", None)
                if not translated or not translated.strip():
                    raise TranslationProviderError("The translation provider returned an empty response")
                return translated.strip()
            except genai.errors.APIError as exc:
                status_code = exc.code
                if status_code in (401, 403):
                    raise TranslationProviderError(
                        f"Gemini rejected the API credentials (HTTP {status_code}). "
                        "Check the key in backend/.env and confirm Gemini API access is enabled."
                    ) from exc
                if status_code == 400:
                    raise TranslationProviderError(
                        "Gemini rejected the request (HTTP 400). Check the configured model name "
                        "and confirm the model is available to this API key."
                    ) from exc
                if status_code == 404:
                    raise TranslationProviderError(
                        "The configured Gemini model was not found (HTTP 404). "
                        "Set GEMINI_MODEL to a model available to your API key."
                    ) from exc
                if status_code == 429:
                    raise TranslationProviderError(
                        "Gemini quota or rate limit reached (HTTP 429). Check the API key's quota "
                        "and billing, then try again."
                    ) from exc
                if status_code >= 500:
                    if attempt < max_attempts - 1:
                        time.sleep(2**attempt)
                        continue
                    raise TranslationProviderError(
                        f"Gemini is temporarily unavailable (HTTP {status_code}). Try again shortly."
                    ) from exc
                raise TranslationProviderError(
                    f"Gemini request failed (HTTP {status_code}). Check the API key, model, and API access."
                ) from exc
            except TranslationProviderError:
                raise
            except Exception as exc:
                exception_name = type(exc).__name__
                transient = exception_name in {
                    "Timeout",
                    "TimeoutException",
                    "ConnectError",
                    "ConnectionError",
                    "ConnectTimeout",
                    "ReadTimeout",
                }
                if transient and attempt < max_attempts - 1:
                    time.sleep(2**attempt)
                    continue
                logger.error("Gemini request failed with %s", exception_name)
                if exception_name in {"Timeout", "TimeoutException", "ConnectTimeout", "ReadTimeout"}:
                    raise TranslationProviderError(
                        "Gemini request timed out. Check your connection or increase "
                        "TRANSLATION_TIMEOUT_SECONDS in backend/.env."
                    ) from exc
                if exception_name in {"ConnectError", "ConnectionError"}:
                    raise TranslationProviderError(
                        "Could not connect to Gemini. Check your internet connection and try again."
                    ) from exc
                raise TranslationProviderError(
                    "Gemini request failed unexpectedly. Check the backend terminal for the error type."
                ) from exc
