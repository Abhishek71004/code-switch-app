import json
import re
from pathlib import Path
from typing import Literal

import joblib

Language = Literal["en", "hi", "bn", "mixed", "ambiguous", "other", "unknown"]

ENGLISH_WORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "with", "for", "is", "are",
    "was", "were", "be", "today", "tomorrow", "meeting", "schedule", "busy", "let",
    "reschedule", "coding", "python", "study", "exam", "college", "hello", "need",
    "like", "really", "go", "will", "have", "so", "this", "that", "my", "our",
}
HINDI_ROMAN_WORDS = {
    "aaj", "kal", "mera", "mujhe", "bahut", "hai", "pasand", "kaise", "aap", "nahi",
    "nahin", "main", "mein", "mera", "meri", "kya", "se", "ko", "aur", "college",
    "mein", "gaya", "gaya", "jaunga", "jaana", "paani", "meeting",
}
BENGALI_ROMAN_WORDS = {"ami", "amake", "tumi", "jabo", "jani", "ache", "amar", "kollege"}
AMBIGUOUS_WORDS = {"main", "is", "to", "me"}
DEVANAGARI_RE = re.compile(r"[ऀ-\u097f]")
BENGALI_RE = re.compile(r"[ঀ-\u09ff]")


class LanguageDetector:
    def __init__(self):
        project_root = Path(__file__).resolve().parents[3]
        model_path = project_root / "ml" / "models" / "language_model.joblib"
        metadata_path = model_path.with_suffix(".json")
        self.model = None
        self.metadata = {"source": "dictionary-fallback", "classes": []}
        if model_path.exists():
            try:
                self.model = joblib.load(model_path)
                self.metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            except Exception:
                self.model = None

    def predict_word(self, word: str, previous: str | None = None, following: str | None = None) -> dict:
        if not word:
            return {"language": "unknown", "confidence": 0.0, "source": "dictionary"}
        if word.isdigit():
            return {"language": "other", "confidence": 1.0, "source": "rules"}

        lower = word.lower()
        if DEVANAGARI_RE.search(word):
            return {"language": "hi", "confidence": 0.95, "source": "script"}
        if BENGALI_RE.search(word):
            return {"language": "bn", "confidence": 0.95, "source": "script"}

        if lower in AMBIGUOUS_WORDS:
            if lower == "to" and following and following.lower() in {"study", "college", "coding"}:
                return {"language": "en", "confidence": 0.55, "source": "context"}
            if lower in {"main", "me"}:
                return {"language": "hi", "confidence": 0.55, "source": "context"}
            if lower == "is":
                return {"language": "en", "confidence": 0.65, "source": "context"}

        if lower in ENGLISH_WORDS and lower not in HINDI_ROMAN_WORDS:
            return {"language": "en", "confidence": 0.85, "source": "dictionary"}
        if lower in HINDI_ROMAN_WORDS:
            return {"language": "hi", "confidence": 0.85, "source": "dictionary"}
        if lower in BENGALI_ROMAN_WORDS:
            return {"language": "bn", "confidence": 0.85, "source": "dictionary"}

        if self.model is not None:
            context = f"{previous or '<START>'} || {word} || {following or '<END>'}"
            try:
                predicted = str(self.model.predict([context])[0])
                confidence = 0.0
                if hasattr(self.model, "predict_proba"):
                    confidence = float(max(self.model.predict_proba([context])[0]))
                return {"language": predicted, "confidence": round(confidence, 3), "source": "trained-model"}
            except Exception:
                pass

        return {"language": "unknown", "confidence": 0.0, "source": "dictionary"}
