from fastapi.testclient import TestClient

from sahay.config import Settings
from sahay.main import create_app


def test_live_health_is_available_without_credentials():
    app = create_app(Settings(openai_api_key="", sarvam_tool_token=""))
    with TestClient(app) as client:
        response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "alive"}


def test_readiness_requires_credentials_and_client():
    app = create_app(Settings(openai_api_key="", sarvam_tool_token=""))
    with TestClient(app) as client:
        response = client.get("/health/ready")
    assert response.status_code == 503


def test_readiness_is_successful_when_integrations_are_configured(client):
    response = client.get("/health/ready")
    assert response.status_code == 204
