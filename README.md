# CodeSwitch AI

CodeSwitch AI is a full-stack multilingual code-switching translation project built with React, FastAPI, SQLite, scikit-learn, and Gemini. It identifies words as English, Hindi, Bengali, or ambiguous/unknown, detects code-switching, and translates the complete sentence with contextual language metadata.

## Features

- React/Vite responsive frontend with light and dark themes
- FastAPI REST API and Swagger documentation
- Unicode-aware preprocessing and word-level tokenization
- Dictionary baseline plus char n-gram trained language classifier
- Code-switch language distribution and switching points
- Gemini contextual translation provider abstraction
- SQLite translation history
- Analytics and model status pages
- Public deployment configurations for Render and Vercel

## Prerequisites

- Python 3.10 or newer
- Node.js 18 or newer
- npm
- Optional Gemini API key

## Backend setup

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

Before starting the backend, open `backend/.env` and set `GEMINI_API_KEY` to your own key. Keep `GEMINI_MODEL=gemini-3.8-flash` unless you choose another model listed in Google's [Gemini models documentation](https://ai.google.dev/gemini-api/docs/models). Never put the key in `.env.example` or frontend files. Keep this backend terminal running.

The backend starts and performs detection without a key, but live translation requires valid Gemini credentials. Temporary Gemini server/network errors are retried up to two times with increasing delays; the browser request timeout allows those retries to finish. If you change `.env`, restart the backend so it reloads the setting. If a model returns HTTP 404, verify the `GEMINI_MODEL` name against Google's current model list and confirm the model is available to your API key. Other errors identify invalid credentials, quota limits, or network timeouts.

## Frontend setup

Open a second terminal at the project root and run:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Swagger is available at `http://localhost:8000/docs`.

## Machine learning pipeline

```powershell
cd ml
..\backend\.venv\Scripts\python.exe scripts\prepare_data.py
..\backend\.venv\Scripts\python.exe scripts\train_model.py
..\backend\.venv\Scripts\python.exe scripts\evaluate_model.py
```

Use the backend virtual environment so the training scikit-learn version matches the model-serving dependency. The bundled CSV is a small development dataset, not an academic benchmark. Replace it with a properly licensed and documented PHINC/LinCE-compatible dataset before making claims about benchmark performance.

## Tests

```powershell
cd backend
.venv\Scripts\Activate.ps1
pytest -q
```

Frontend build:

```powershell
cd frontend
npm run build
```

## Deployment

See [DEPLOYMENT.md](./DEPLOYMENT.md) for the Vercel/Render setup, privacy and rate-limit configuration, free-tier constraints, and post-deployment checks. The project is not publicly deployed yet; no live URLs are claimed.
