import json
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "datasets" / "prepared_language_tokens.csv"
MODEL = ROOT / "models" / "language_model.joblib"
RESULT = ROOT / "results"


def main():
    if not SOURCE.exists():
        raise SystemExit("Prepared dataset missing. Run prepare_data.py first.")

    data = pd.read_csv(SOURCE, encoding="utf-8")
    model = make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=1),
        LogisticRegression(max_iter=1000, class_weight="balanced"),
    )
    model.fit(data["context"], data["label"])

    MODEL.parent.mkdir(parents=True, exist_ok=True)
    RESULT.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL)
    metadata = {
        "source": "trained-model",
        "algorithm": "Char n-gram TF-IDF + Logistic Regression",
        "scikit_learn_version": sklearn.__version__,
        "classes": sorted(data["label"].unique().tolist()),
        "training_examples": len(data),
        "dataset": "Small manually labeled development dataset; not a benchmark",
    }
    MODEL.with_suffix(".json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Trained model saved to {MODEL}")


if __name__ == "__main__":
    main()
