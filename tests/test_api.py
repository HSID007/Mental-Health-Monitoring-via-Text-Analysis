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


def test_clinician_dashboard_html():
    response = client.get("/clinician")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Clinician Screening" in response.text


def test_explain_and_batch_endpoints():
    exp = client.post("/explain", json={"text": "I feel hopeless and very tired lately."})
    assert exp.status_code == 200
    assert len(exp.json()["attributions"]) > 0

    batch = client.post("/predict/batch", json={"texts": ["Feeling great today!", "Very anxious about work."]})
    assert batch.status_code == 200
    assert batch.json()["count"] == 2


def test_csv_and_pdf_endpoints():
    csv_bytes = b"text\nI feel calm today\nI feel overwhelmed and anxious\n"
    csv_res = client.post(
        "/predict/csv",
        files={"file": ("sample.csv", csv_bytes, "text/csv")},
        data={"text_column": "text"},
    )
    assert csv_res.status_code == 200
    assert csv_res.json()["count"] == 2

    pdf_res = client.post(
        "/report/pdf",
        json={
            "text": "Sample journal entry.",
            "prediction": "Normal",
            "confidence": 0.95,
            "probabilities": {"Normal": 0.95, "Depression": 0.02, "Anxiety": 0.02, "Suicidal": 0.01},
            "risk_score": 23.8,
            "risk_level": "Low Risk",
            "recommendation": "Keep healthy habits.",
            "sentiment": "Positive",
            "emotions": {"Joy": 0.8, "Sadness": 0.2},
        },
    )
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert pdf_res.content.startswith(b"%PDF")
