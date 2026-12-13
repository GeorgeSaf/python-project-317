from fastapi.testclient import TestClient

from page_analyzer import app
from page_analyzer.config import Settings

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert "Page Analyzer" in response.text


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_docs():
    assert client.get("/docs").status_code == 200


def test_settings(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    assert Settings().secret_key == "test-secret"
