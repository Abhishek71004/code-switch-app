import re
from dataclasses import dataclass
from typing import Iterable

TOKEN_RE = re.compile(r"\w+|[^\w\s]", re.UNICODE)


@dataclass(frozen=True)
class Token:
    word: str
    start: int
    end: int
    kind: str


def tokenize(text: str) -> list[Token]:
    return [
        Token(match.group(), match.start(), match.end(), "word" if match.group()[0].isalnum() or match.group()[0] == "_" else "punctuation")
        for match in TOKEN_RE.finditer(text)
    ]


def language_tokens(tokens: Iterable[Token]) -> list[Token]:
    return [token for token in tokens if token.kind == "word"]
