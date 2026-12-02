import asyncio
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass


class TranslationProviderError(Exception):
    pass


class TranslationProvider(ABC):
    @abstractmethod
    def translate(self, text: str, target_language: str, language_context: dict) -> str:
        raise NotImplementedError
