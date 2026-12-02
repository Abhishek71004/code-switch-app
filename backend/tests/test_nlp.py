from app.nlp.preprocessing import normalize_text
from app.nlp.tokenizer import tokenize
from app.nlp.language_detector import LanguageDetector
from app.nlp.code_switch_detector import analyze
from pathlib import Path
import sklearn


def test_normalization_preserves_punctuation():
    assert normalize_text("  Aaj   ka\nmeeting  ") == "Aaj ka meeting"


def test_word_and_punctuation_tokenization():
    tokens = tokenize("Mujhe coding hai.")
    assert [token.word for token in tokens] == ["Mujhe", "coding", "hai", "."]
    assert tokens[-1].kind == "punctuation"


def test_dictionary_predictions():
    detector = LanguageDetector()
    assert detector.predict_word("Mujhe")["language"] == "hi"
    assert detector.predict_word("coding")["language"] == "en"
    assert detector.predict_word("আমার")["language"] == "bn"


def test_code_switch_distribution_excludes_punctuation():
    analysis = analyze([
        {"word": "Mujhe", "language": "hi"},
        {"word": "coding", "language": "en"},
        {"word": ".", "language": "punctuation"},
    ])
    assert analysis["is_code_switched"] is True
    assert analysis["language_distribution"] == {"hi": 50.0, "en": 50.0}


def test_bundled_trained_model_is_loaded():
    detector = LanguageDetector()
    model_path = Path(__file__).resolve().parents[2] / "ml" / "models" / "language_model.joblib"
    assert model_path.exists()
    assert detector.model is not None
    assert detector.metadata["source"] == "trained-model"
    assert detector.metadata["scikit_learn_version"] == sklearn.__version__
