import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "datasets" / "dev_language_tokens.csv"
OUTPUT = ROOT / "datasets" / "prepared_language_tokens.csv"


def main():
    data = pd.read_csv(SOURCE, encoding="utf-8")
    data["word"] = data["word"].astype(str).str.strip()
    data["previous"] = data["previous"].fillna("<START>").astype(str).str.strip()
    data["following"] = data["following"].fillna("<END>").astype(str).str.strip()
    data["context"] = data["previous"] + " || " + data["word"] + " || " + data["following"]
    data = data[data["label"].isin(["en", "hi", "bn"])].copy()
    data.to_csv(OUTPUT, index=False, encoding="utf-8")
    print(f"Prepared {len(data)} development examples at {OUTPUT}")


if __name__ == "__main__":
    main()
