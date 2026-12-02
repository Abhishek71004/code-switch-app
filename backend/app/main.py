import json
from collections import defaultdict, deque
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from threading import Lock
from time import monotonic

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database import Base, engine, get_db
from app.models.history import TranslationHistory
from app.schemas.api import TranslationRequest
from app.services.pipeline import TranslationPipeline
from app.services.translation_provider import TranslationProviderError
from app.nlp.preprocessing import normalize_text

settings = get_settings()
Base.metadata.create_all(bind=engine)
pipeline = TranslationPipeline()

app = FastAPI(
    title="CodeSwitch AI API",
    description="Context-aware multilingual code-switching translation API",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

translation_windows: dict[str, deque[float]] = defaultdict(deque)
translation_daily_count = 0
translation_daily_date = datetime.now(timezone.utc).date()
translation_limiter_lock = Lock()


@app.middleware("http")
async def limit_translation_requests(request: Request, call_next):
    global translation_daily_count, translation_daily_date

    if request.url.path != "/api/translate" or request.method != "POST":
        return await call_next(request)

    now = monotonic()
    today = datetime.now(timezone.utc).date()
    client_ip = request.client.host if request.client else "unknown"

    with translation_limiter_lock:
        if today != translation_daily_date:
            translation_daily_count = 0
            translation_daily_date = today

        if translation_daily_count >= settings.max_daily_translations:
            tomorrow = datetime.combine(today + timedelta(days=1), time.min, tzinfo=timezone.utc)
            retry_after = max(1, int((tomorrow - datetime.now(timezone.utc)).total_seconds()))
            return JSONResponse(
                status_code=429,
                content={"detail": "The application's daily translation limit has been reached. Try again tomorrow."},
                headers={"Retry-After": str(retry_after)},
            )

        requests = translation_windows[client_ip]
        while requests and now - requests[0] >= 60:
            requests.popleft()
        if len(requests) >= settings.translation_rate_limit_per_minute:
            retry_after = max(1, int(60 - (now - requests[0])))
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many translation requests. Please wait before trying again."},
                headers={"Retry-After": str(retry_after)},
            )

        requests.append(now)
        translation_daily_count += 1

    return await call_next(request)


@app.exception_handler(TranslationProviderError)
async def provider_error_handler(request: Request, exc: TranslationProviderError):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": "codeswitch-ai",
        "history_enabled": settings.translation_history_enabled,
    }


@app.post("/api/detect")
def detect(payload: TranslationRequest):
    if len(payload.text) > settings.max_input_length:
        raise HTTPException(status_code=413, detail="Input exceeds the configured maximum length")
    return pipeline.analyze_text(normalize_text(payload.text))


@app.post("/api/translate")
def translate(payload: TranslationRequest, db: Session = Depends(get_db)):
    if len(payload.text) > settings.max_input_length:
        raise HTTPException(status_code=413, detail="Input exceeds the configured maximum length")
    try:
        result = pipeline.translate(payload.text, payload.target_language)
    except TranslationProviderError:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Translation could not be completed") from exc

    if settings.translation_history_enabled:
        db.add(TranslationHistory(
            original_text=result["original_text"],
            translated_text=result["translated_text"],
            detected_languages=",".join(result["detected_languages"]),
            target_language=result["target_language"],
            provider=result["translation_provider"],
            processing_time_ms=result["processing_time_ms"],
        ))
        db.commit()
    return result


@app.get("/api/languages")
def languages():
    return {
        "targets": [
            {"code": "en", "name": "English"},
            {"code": "hi", "name": "Hindi"},
            {"code": "bn", "name": "Bengali"},
        ],
        "detected": [
            {"code": "en", "name": "English"},
            {"code": "hi", "name": "Hindi"},
            {"code": "bn", "name": "Bengali"},
        ],
    }


@app.get("/api/history")
def history(db: Session = Depends(get_db)):
    if not settings.translation_history_enabled:
        raise HTTPException(status_code=404, detail="Server-side history is disabled")
    rows = db.query(TranslationHistory).order_by(TranslationHistory.created_at.desc()).all()
    return [
        {
            "id": row.id,
            "original_text": row.original_text,
            "translated_text": row.translated_text,
            "detected_languages": row.detected_languages.split(",") if row.detected_languages else [],
            "target_language": row.target_language,
            "provider": row.provider,
            "processing_time_ms": row.processing_time_ms,
            "created_at": row.created_at.isoformat(),
        }
        for row in rows
    ]


@app.delete("/api/history/{history_id}")
def delete_history(history_id: int, db: Session = Depends(get_db)):
    if not settings.translation_history_enabled:
        raise HTTPException(status_code=404, detail="Server-side history is disabled")
    row = db.query(TranslationHistory).filter(TranslationHistory.id == history_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="History entry not found")
    db.delete(row)
    db.commit()
    return {"deleted": history_id}


@app.delete("/api/history")
def clear_history(db: Session = Depends(get_db)):
    if not settings.translation_history_enabled:
        raise HTTPException(status_code=404, detail="Server-side history is disabled")
    db.query(TranslationHistory).delete()
    db.commit()
    return {"deleted": "all"}


@app.get("/api/analytics")
def analytics():
    backend_dir = Path(__file__).resolve().parents[2]
    candidates = [
        backend_dir.parent / "ml" / "results" / "evaluation.json",
        backend_dir / "ml" / "results" / "evaluation.json",
    ]
    for path in candidates:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    return {
        "status": "not_evaluated",
        "language_identification": None,
        "translation": None,
        "dataset": "No evaluation run has produced results yet.",
        "approach_comparison": [],
    }


@app.get("/api/models")
def models():
    return {
        "language_detector": {
            "name": "Char/word contextual logistic classifier",
            "source": pipeline.detector.metadata.get("source", "dictionary-fallback"),
            "available": pipeline.detector.model is not None,
        },
        "translation": {
            "name": settings.gemini_model,
            "provider": "gemini",
            "configured": bool(settings.gemini_api_key),
        },
    }
