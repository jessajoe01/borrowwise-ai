from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_module_ping_routes():
    for module in ("profile", "loans", "assessments"):
        response = client.get(f"/api/{module}/ping")
        assert response.status_code == 200
        assert response.json()["module"] == module