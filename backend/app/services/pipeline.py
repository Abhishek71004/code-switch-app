from time import perf_counter

from app.nlp.preprocessing import normalize_text
from app.nlp.tokenizer import tokenize
from app.nlp.language_detector import LanguageDetector
from app.nlp.code_switch_detector import analyze
from app.services.gemini_provider import GeminiProvider


class TranslationPipeline:
    def __init__(self):
        self.detector = LanguageDetector()
        self.provider = GeminiProvider()

    def analyze_text(self, text: str) -> dict:
        normalized = normalize_text(text)
        tokens = tokenize(normalized)
        word_tokens = [token for token in tokens if token.kind == "word"]
        prediction_tokens = []

        for index, token in enumerate(word_tokens):
            previous = word_tokens[index - 1].word if index > 0 else None
            following = word_tokens[index + 1].word if index + 1 < len(word_tokens) else None
            prediction = self.detector.predict_word(token.word, previous, following)
            prediction_tokens.append({
                "word": token.word,
                "start": token.start,
                "end": token.end,
                **prediction,
            })

        analysis = analyze([
            *prediction_tokens,
            *[
                {"word": token.word, "language": "punctuation", "confidence": 1.0, "source": "rules"}
                for token in tokens if token.kind != "word"
            ],
        ])
        return {
            "original_text": text,
            "normalized_text": normalized,
            "tokens": prediction_tokens,
            **analysis,
            "prediction_source": self.detector.metadata.get("source", "dictionary-fallback"),
        }

    def translate(self, text: str, target_language: str) -> dict:
        started = perf_counter()
        analysis = self.analyze_text(text)
        translated = self.provider.translate(
            analysis["normalized_text"],
            target_language,
            {
                "detected_languages": analysis["detected_languages"],
                "dominant_language": analysis["dominant_language"],
                "tokens": [
                    {"word": token["word"], "language": token["language"]}
                    for token in analysis["tokens"]
                ],
            },
        )
        elapsed_ms = round((perf_counter() - started) * 1000, 2)
        return {
            "original_text": text,
            "translated_text": translated,
            "target_language": target_language,
            "detected_languages": analysis["detected_languages"],
            "is_code_switched": analysis["is_code_switched"],
            "tokens": analysis["tokens"],
            "language_distribution": analysis["language_distribution"],
            "dominant_language": analysis["dominant_language"],
            "switch_points": analysis["switch_points"],
            "unknown_count": analysis["unknown_count"],
            "ambiguous_count": analysis["ambiguous_count"],
            "processing_time_ms": elapsed_ms,
            "translation_provider": self.provider.name,
            "prediction_source": analysis["prediction_source"],
        }
