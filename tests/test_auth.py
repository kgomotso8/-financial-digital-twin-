import os
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from src.core.config import settings
import jwt

# Helper to create a valid JWT token
def create_token():
    payload = {"sub": "test_user"}
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm="HS256")
    return token

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

def test_protected_twin_state(client):
    token = create_token()
    response = client.get("/api/v1/twin/demo", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert "twin_id" in response.json()

def test_protected_forecast(client):
    token = create_token()
    response = client.get("/api/v1/twin/demo/forecast", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert "days_to_dip" in response.json()

def test_invalid_token(client):
    response = client.get("/api/v1/twin/demo", headers={"Authorization": "Bearer invalidtoken"})
    assert response.status_code == 403
