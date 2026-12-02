# Research Findings

## Technology status

- **Gemini API:** Google exposes Gemini through its official `google-genai` SDK and API key credentials. The project uses the SDK, environment variables, retry logic, timeout configuration, and clear provider errors.
- **scikit-learn:** Suitable for a practical first language classifier. Character TF-IDF with contextual features and Logistic Regression provides a reproducible, low-resource baseline.
- **LinCE:** A code-switching benchmark covering multiple language pairs/tasks. Availability and exact licensing must be checked before use; no benchmark download was assumed in this implementation.
- **PHINC:** A Hinglish-English transliteration-aware translation dataset commonly used for code-mixed translation research. The repository provides scripts and limitation notes but not a downloaded dataset.
- **MuRIL:** A multilingual Indian language model with Romanized counterparts. It is useful as a future token-classification or embedding base, but downloading and fine-tuning it requires substantial dependencies and compute.
- **XLM-RoBERTa:** A practical multilingual Transformer for future fine-tuning. It is less specialized than MuRIL for Indic languages.
- **mBART/mT5:** Strong sequence-to-sequence alternatives for research, but may require more memory and careful licensed dataset preparation.
- **IndicTrans2/IndicTrans:** AI4Bharat models are suitable for future Indian-language translation experiments. Hardware, model size, and license must be verified before integration.

## Selected architecture

The initial implementation uses a character n-gram TF-IDF + Logistic Regression classifier with neighboring-token context. Script rules handle Devanagari and Bengali; dictionaries handle high-confidence Romanized words. A clear dictionary fallback remains if no trained model exists. Gemini translates the complete original sentence and receives detected language metadata. This is not word-by-word translation.

## Datasets

- Development: `ml/datasets/dev_language_tokens.csv`, manually labeled and small.
- External: PHINC for translation evaluation and LinCE or another suitable code-switching corpus for language identification. Download instructions and license checks are required before benchmark use.
- No large external dataset or model has been downloaded and no benchmark score is fabricated.

## Hardware

The initial classifier and FastAPI application run on a normal laptop CPU. Transformer fine-tuning, mBART, mT5, IndicTrans, and MuRIL can require a GPU and significantly more RAM. Start with CPU-compatible evaluation and document a future GPU recommendation.

## Known limitations

- Romanized language ambiguity remains challenging.
- The bundled development dataset is not a held-out research dataset.
- Dictionary/script fallback can mislabel English words containing Indic scripts.
- Gemini availability, cost, and response quality depend on valid credentials.
- Transliteration is not automatically enabled.

## References

- Google Gemini API documentation: https://ai.google.dev/gemini-api/docs
- Hugging Face Transformers: https://huggingface.co/docs/transformers
- MuRIL model: https://huggingface.co/google/muril-base-cased
- scikit-learn: https://scikit-learn.org/
- LinCE: https://github.com/calpt/Lince
- PHINC: https://github.com/Shalini69/PHINC
- XLM-RoBERTa: https://huggingface.co/FacebookAI/xlm-roberta-base
- IndicTrans2: https://github.com/AI4Bharat/IndicTrans2
