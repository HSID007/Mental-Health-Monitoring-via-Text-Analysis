import pytest
from fastapi.testclient import TestClient
from src.api import app

client = TestClient(app)

def test_api_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "service" in response.json()
    assert "active_model_type" in response.json()

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_prediction_endpoint_valid():
    response = client.post(
        "/predict",
        json={"text": "I feel extremely anxious and worried about everything."}
    )
    assert response.status_code == 200
    data = response.json()
    assert "prediction" in data
    assert "risk_score" in data
    assert "traffic_light" in data
    assert "emotions" in data

def test_prediction_endpoint_empty():
    response = client.post(
        "/predict",
        json={"text": "   "}
    )
    # Fastapi validation or Custom HTTP exception
    assert response.status_code == 400
    assert "detail" in response.json()
