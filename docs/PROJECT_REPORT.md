# CodeSwitch AI Project Report

## 1. Introduction

CodeSwitch AI is a full-stack code-mixed translation application for English, Romanized Hindi/Hinglish, Romanized Bengali/Benglish, and Hindi/Bengali scripts. The application identifies individual language tokens and sends the complete sentence to a contextual translation provider.

## 2. Implementation

- React and Vite provide the responsive interface.
- FastAPI provides REST APIs and Swagger.
- SQLAlchemy and SQLite persist local translation history.
- NFC Unicode normalization and Unicode regex tokenization preprocess text.
- A script/dictionary baseline provides immediate language decisions.
- A char n-gram TF-IDF + Logistic Regression model can be trained locally.
- Gemini is used through a provider abstraction when configured.
- Recharts visualizes language distribution.

## 3. Measured evaluation

Use `python scripts/prepare_data.py`, `python scripts/train_model.py`, and `python scripts/evaluate_model.py`, then read `ml/results/evaluation.json`. The bundled dataset is a development-only, manually labeled corpus. Metrics generated from it must not be described as a public benchmark result.

## 4. Limitations

The system cannot claim universal multilingual support. Romanized ambiguity, misspellings, slang, rare words, API downtime, and limited datasets can reduce accuracy. External benchmark datasets and larger pretrained models remain future work.

## 5. Academic contribution

The project makes word-level identification independently inspectable and combines it with complete-sentence contextual translation. It includes a reproducible ML training/evaluation pipeline and honest model-status reporting rather than presenting API translation as a learned language model.
