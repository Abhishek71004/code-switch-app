# System Architecture

```text
React UI
  -> FastAPI
  -> Unicode preprocessing
  -> Unicode-aware tokenization
  -> word-level language detector
  -> code-switch detector
  -> Gemini provider with original sentence and language metadata
  -> validated JSON response
  -> SQLite history and React visualization
```

The frontend never receives or stores API credentials. The dictionary fallback is independent of the trained classifier. Translation is performed once over the complete sentence to preserve context.
