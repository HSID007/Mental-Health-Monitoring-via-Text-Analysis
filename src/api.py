import os
import json
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict
from src.predict import MentalHealthPredictor

app = FastAPI(
    title="Mental Health Diagnostics API",
    description="Production-grade inference API for text analysis and mental health screening.",
    version="1.0.0"
)

# Enable CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Initialize Predictor
predictor = MentalHealthPredictor(model_type="roberta")

class PredictionRequest(BaseModel):
    text: str = Field(..., example="I feel extremely anxious and cannot focus on my daily activities.")

class PredictionResponse(BaseModel):
    prediction: str = Field(..., description="Classification category (Normal, Depression, Anxiety, Suicidal)")
    confidence: float = Field(..., description="Classification probability score")
    probabilities: Dict[str, float] = Field(..., description="Class probabilities breakdown")
    risk_score: float = Field(..., description="Evaluated emotional risk rating scale (0-100)")
    risk_level: str = Field(..., description="Risk category severity level")
    traffic_light: str = Field(..., description="Risk warning light indicator (Green, Yellow, Orange, Red)")
    sentiment: str = Field(..., description="Overall text polarity sentiment")
    emotions: Dict[str, float] = Field(..., description="Secondary emotions probabilities intensity mapping")
    recommendation: str = Field(..., description="Mental support recommendation text")

def save_patient_log(text: str, result: dict):
    os.makedirs("outputs", exist_ok=True)
    log_path = "outputs/patient_logs.json"
    logs = []
    if os.path.exists(log_path):
        try:
            with open(log_path, "r") as f:
                logs = json.load(f)
        except Exception:
            logs = []
            
    log_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "text": text,
        "prediction": result.get("prediction"),
        "confidence": float(result.get("confidence", 0.0)),
        "risk_score": float(result.get("risk_score", 0.0)),
        "risk_level": result.get("risk_level"),
        "traffic_light": result.get("traffic_light"),
        "sentiment": result.get("sentiment"),
        "recommendation": result.get("recommendation"),
        "emotions": result.get("emotions", {})
    }
    logs.insert(0, log_entry)  # Push newest first
    with open(log_path, "w") as f:
        json.dump(logs, f, indent=4)

@app.get("/")
def read_root():
    return {
        "service": "Mental Health Diagnostics Engine",
        "version": "1.0.0",
        "supported_classes": ["Normal", "Depression", "Anxiety", "Suicidal"],
        "active_model_type": predictor.model_type
    }

@app.post("/predict", response_model=PredictionResponse)
def get_prediction(payload: PredictionRequest):
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Input text parameter cannot be empty.")
    
    try:
        prediction_results = predictor.predict(payload.text)
        # Log to shared outputs folder for Clinician access
        save_patient_log(payload.text, prediction_results)
        return prediction_results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference pipeline execution error: {str(e)}")

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "active_model": predictor.model_type
    }
