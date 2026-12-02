import re
import unicodedata

WHITESPACE_RE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Normalize Unicode and whitespace without deleting meaning-bearing punctuation."""
    normalized = unicodedata.normalize("NFC", text)
    normalized = WHITESPACE_RE.sub(" ", normalized).strip()
    return normalized
