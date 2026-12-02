# Beginner Learning Guide

## 1. Unicode preprocessing

`backend/app/nlp/preprocessing.py` uses NFC normalization so equivalent Unicode characters become consistent, while preserving punctuation. Important concept: normalization makes Indic text comparisons reliable without deleting meaning.

## 2. Tokenization

`tokenizer.py` returns visible word tokens and punctuation tokens with start/end positions. Transformer subword tokens are intentionally kept separate. This makes frontend highlighting understandable.

## 3. Language identification

`language_detector.py` first applies script and dictionary rules, then loads `ml/models/language_model.joblib` when available. The model is a character n-gram TF-IDF + Logistic Regression classifier. Neighboring words are included as context.

## 4. Code-switch detection

`code_switch_detector.py` counts only recognized language tokens. Punctuation, numbers, unknown words, and ambiguous words are excluded from language percentages. Switching points identify adjacent language changes.

## 5. Translation provider

`gemini_provider.py` implements a provider abstraction. It sends the complete sentence to Gemini, not each word, and adds language metadata. The key lives in environment variables.

## 6. FastAPI

`main.py` validates request schemas, creates JSON responses, handles provider failures, initializes SQLite, and exposes Swagger at `/docs`.

## 7. React

`App.jsx` renders the translator, history, analytics, and about views. `services/api.js` centralizes HTTP calls. `styles.css` implements responsive and dark themes.

## 8. Evaluation

The scripts prepare data, train a model, and calculate accuracy, precision, recall, F1, and a confusion matrix. These are real results for the supplied dataset; they are not benchmark claims.
