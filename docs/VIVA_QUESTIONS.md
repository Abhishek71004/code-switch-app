# Viva Questions and Answers

1. **What is code-switching?** Switching between two or more languages within text or speech.
2. **Why is code-switching difficult?** Words, scripts, spellings, grammar, and context vary across language switches.
3. **What does token-level identification mean?** Assigning a language label to an individual visible word.
4. **What is NFC normalization?** Canonical composition that makes equivalent Unicode representations consistent.
5. **Why preserve punctuation?** Punctuation can affect meaning and sentence structure.
6. **How does the tokenizer differ from a Transformer tokenizer?** It creates visible human words and punctuation instead of subwords.
7. **Why is character TF-IDF useful?** Character n-grams help recognize spelling variations and unseen forms.
8. **What is Logistic Regression?** A statistical classifier that predicts probability distributions over classes.
9. **What is contextual language identification?** Using nearby tokens to resolve ambiguous words.
10. **Why are `main`, `is`, `to`, and `me` ambiguous?** They can occur in English or Romanized Hindi contexts.
11. **What is a language distribution denominator?** Recognized language words, excluding punctuation and non-language tokens.
12. **What is a switching point?** A position where adjacent language-bearing tokens have different labels.
13. **Why translate the whole sentence?** It preserves grammar and meaning better than independent word translation.
14. **What is a provider abstraction?** A common interface that allows translation engines to be replaced.
15. **Why keep API keys in environment variables?** Secrets remain outside source code and frontend bundles.
16. **What prompt-injection risk exists?** User text could attempt to alter system instructions; the provider prompt treats it as translation data.
17. **What is a low-confidence token?** A prediction with weak evidence and increased ambiguity risk.
18. **What is unknown versus ambiguous?** Unknown has no recognized source; ambiguous has plausible competing languages.
19. **What is Hinglish?** Romanized Hindi or Hindi-English code-mixed text.
20. **What is Benglish?** Romanized Bengali or Bengali-English code-mixed text.
21. **What is MuRIL?** A model pretrained on Indian languages and transliterated counterparts.
22. **What is XLM-RoBERTa?** A multilingual Transformer encoder pretrained with masked language modeling.
23. **What is mT5?** A multilingual text-to-text sequence model.
24. **What is mBART?** A multilingual sequence-to-sequence model pretrained for reconstruction and translation.
25. **What is IndicTrans2?** An AI4Bharat Indic language translation model family.
26. **What is PHINC?** A Hinglish-English parallel code-mixed translation dataset.
27. **What is LinCE?** A benchmark for several code-switching tasks and language pairs.
28. **What is SacreBLEU?** A standardized implementation of BLEU for translation evaluation.
29. **What is chrF?** A character n-gram based translation metric useful for morphology.
30. **Why should BLEU be supplemented?** BLEU may miss valid paraphrases and character-level differences.
31. **What is accuracy?** The fraction of all examples correctly classified.
32. **What is precision?** Of predicted items in a class, the fraction actually belonging to it.
33. **What is recall?** Of actual items in a class, the fraction correctly found.
34. **What is macro F1?** The unweighted mean F1 across classes.
35. **What is a confusion matrix?** A table of actual versus predicted classes.
36. **What is data leakage?** Reusing or accidentally exposing training information in evaluation.
37. **Why use held-out test data?** To estimate performance on unseen examples.
38. **What is stratified splitting?** Preserving class proportions in training and test partitions.
39. **Why use a small development dataset?** To make implementation and unit tests runnable locally.
40. **Why cannot bundled data prove benchmark performance?** It is small, manually labeled, and not a separately held-out academic benchmark.
41. **What is SQLAlchemy?** A Python SQL toolkit and ORM for database operations.
42. **Why is SQLite suitable here?** It is serverless, local, and sufficient for one-user application history.
43. **What is Pydantic used for?** Request validation and typed data schemas.
44. **What is CORS?** Browser-controlled rules that permit or restrict cross-origin HTTP requests.
45. **What is FastAPI?** A modern asynchronous Python framework for typed REST APIs.
46. **What is Vite?** A fast frontend build and development server.
47. **Why use React state?** To update the UI when input, loading, results, or navigation change.
46. **What is Recharts?** A React chart library for responsive visualizations.
47. **What is Axios?** A JavaScript HTTP client used to call the backend.
49. **What is a 503 response?** The server exists but the requested provider is unavailable.
50. **What remaining work would improve the project?** Large licensed datasets, held-out evaluation, human judgments, Transformer fine-tuning, deployment, and per-user history isolation.
