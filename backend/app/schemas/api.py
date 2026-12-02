from typing import Literal
from pydantic import BaseModel, Field, field_validator

TARGET_LANGUAGES = {"en", "hi", "bn"}


class TranslationRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    target_language: str = "en"

    @field_validator("text")
    @classmethod
    def preserve_meaningful_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("text must not be empty or whitespace")
        return value

    @field_validator("target_language")
    @classmethod
    def validate_target(cls, value: str) -> str:
        value = value.lower()
        if value not in TARGET_LANGUAGES:
            raise ValueError("target_language must be one of: en, hi, bn")
        return value
