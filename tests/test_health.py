from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app


def test_health_without_database(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "")
    get_settings.cache_clear()
    try:
        response = TestClient(create_app()).get("/api/v1/health")
    finally:
        get_settings.cache_clear()
    assert response.status_code == 200
    assert response.json() == {"status": "degraded", "database": "not_configured"}
    assert response.headers["X-Request-ID"]


def test_unknown_path_uses_error_envelope():
    response = TestClient(create_app()).get("/api/v1/does-not-exist")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"
