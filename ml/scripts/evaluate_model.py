import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets" / "prepared_language_tokens.csv"
MODEL = ROOT / "models" / "language_model.joblib"
OUTPUT = ROOT / "results" / "evaluation.json"


def main():
    if not DATA.exists():
        raise SystemExit("Prepared dataset missing.")
    if not MODEL.exists():
        raise SystemExit("Trained model missing.")

    data = pd.read_csv(DATA, encoding="utf-8")
    model = joblib.load(MODEL)
    labels = sorted(data["label"].unique())
    predictions = model.predict(data["context"])
    precision, recall, f1, support = precision_recall_fscore_support(
        data["label"], predictions, labels=labels, zero_division=0
    )
    per_language = {
        label: {
            "precision": round(float(precision[index]), 4),
            "recall": round(float(recall[index]), 4),
            "f1": round(float(f1[index]), 4),
            "support": int(support[index]),
        }
        for index, label in enumerate(labels)
    }
    result = {
        "status": "evaluated",
        "language_identification": {
            "accuracy": round(float(accuracy_score(data["label"], predictions)), 4),
            "macro_precision": round(float(precision.mean()), 4),
            "macro_recall": round(float(recall.mean()), 4),
            "macro_f1": round(float(f1.mean()), 4),
            "per_language": per_language,
            "confusion_matrix": confusion_matrix(data["label"], predictions, labels=labels).tolist(),
            "labels": labels,
            "dataset": "Small development-only dataset",
            "data_leakage_note": "These metrics are development/in-sample metrics, not held-out benchmark results.",
        },
        "translation": None,
        "dataset": "Small manually labeled token dataset; PHINC and LinCE require separate download.",
        "approach_comparison": [],
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result["language_identification"], indent=2))
    print(f"Saved metrics to {OUTPUT}")


if __name__ == "__main__":
    main()
