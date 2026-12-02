from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.main import app
from app import main as main_module


class MockProvider:
    name = "mock"

    def translate(self, text, target_language, language_context):
        return "I like coding"


client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_detect_mixed_sentence():
    response = client.post("/api/detect", json={"text": "Mujhe coding pasand hai", "target_language": "en"})
    assert response.status_code == 200
    body = response.json()
    assert body["is_code_switched"] is True
    assert "hi" in body["detected_languages"]
    assert "en" in body["detected_languages"]


def test_empty_input():
    response = client.post("/api/detect", json={"text": "   ", "target_language": "en"})
    assert response.status_code == 422


def test_mocked_translation(monkeypatch):
    monkeypatch.setattr("app.main.pipeline.provider", MockProvider())
    response = client.post("/api/translate", json={"text": "Mujhe coding pasand hai", "target_language": "en"})
    assert response.status_code == 200
    assert response.json()["translated_text"] == "I like coding"


def test_public_server_history_can_be_disabled(monkeypatch):
    monkeypatch.setattr(main_module.settings, "translation_history_enabled", False)
    response = client.get("/api/history")
    assert response.status_code == 404


def test_translation_rate_limit(monkeypatch):
    monkeypatch.setattr(main_module.settings, "translation_history_enabled", False)
    monkeypatch.setattr(main_module.settings, "translation_rate_limit_per_minute", 1)
    monkeypatch.setattr("app.main.pipeline.provider", MockProvider())
    main_module.translation_windows.clear()
    main_module.translation_daily_count = 0
    main_module.translation_daily_date = datetime.now(timezone.utc).date()

    payload = {"text": "Mujhe coding pasand hai", "target_language": "en"}
    assert client.post("/api/translate", json=payload).status_code == 200
    limited = client.post("/api/translate", json=payload)
    assert limited.status_code == 429
    assert limited.headers["retry-after"]
