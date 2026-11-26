from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["application"] == "SecureVoiceBank-AI"
    assert data["status"] == "running"


def test_health_endpoint():
    response = client.get("/api/v1/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["application"] == "SecureVoiceBank-AI"
    assert "timestamp" in data


def test_health_endpoint_returns_version():
    response = client.get("/api/v1/health")

    data = response.json()

    assert data["version"] == "1.0.0"