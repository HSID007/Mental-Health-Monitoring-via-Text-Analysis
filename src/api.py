import os

# Disable unused ML backends before importing ML modules
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("USE_FLAX", "0")
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "true")

import csv
import io
import json
import threading
import time
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, Field

try:
    from fastapi.responses import ORJSONResponse as DefaultResponse
except ImportError:
    DefaultResponse = JSONResponse

from src.explainability import TextExplainer
from src.predict import MentalHealthPredictor

_init_lock = threading.Lock()
_log_lock = threading.Lock()
_LOG_PATH = os.path.join("outputs", "patient_logs.json")
_BENCHMARKS_PATH = os.path.join("outputs", "model_comparison.csv")

predictor: Optional[MentalHealthPredictor] = None
explainer: Optional[TextExplainer] = None


def get_predictor() -> MentalHealthPredictor:
    """Returns the shared predictor instance, initializing lazily if needed."""
    global predictor, explainer
    if predictor is None:
        with _init_lock:
            if predictor is None:
                model_type = os.getenv("MODEL_TYPE", "hybrid")
                instance = MentalHealthPredictor(model_type=model_type)
                instance.warmup()
                predictor = instance
                explainer = TextExplainer(instance)
    return predictor


def get_explainer() -> TextExplainer:
    """Returns the shared batched LOO explainer instance."""
    global explainer
    if explainer is None:
        pred = get_predictor()
        with _init_lock:
            if explainer is None:
                explainer = TextExplainer(pred)
    return explainer


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Loads and warms up the inference model once on server startup."""
    get_predictor()
    yield


app = FastAPI(
    title="Mental Health Diagnostics API",
    description="High-performance inference API for text analysis and mental health screening.",
    version="1.1.0",
    default_response_class=DefaultResponse,
    lifespan=lifespan,
)

# Configure CORS from environment variable (safe local defaults)
_default_origins = (
    "http://localhost:5173,http://127.0.0.1:5173,"
    "http://localhost:8501,http://127.0.0.1:8501"
)
allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", _default_origins).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    response.headers["X-Process-Time-Ms"] = f"{elapsed_ms:.2f}"
    return response


class PredictionRequest(BaseModel):
    text: str = Field(..., example="I feel extremely anxious and cannot focus on my daily activities.")
    patient: Optional[str] = Field(default=None, description="Patient display name (patient app submissions)")
    source: Optional[str] = Field(default="patient", description="patient | clinician (clinician runs are not logged)")


class BatchPredictionRequest(BaseModel):
    texts: List[str] = Field(..., min_length=1, max_length=128)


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


class BatchPredictionResponse(BaseModel):
    results: List[PredictionResponse]
    count: int


class TokenAttribution(BaseModel):
    word: str
    score: float


class ExplainResponse(BaseModel):
    prediction: str
    confidence: float
    probabilities: Dict[str, float]
    attributions: List[TokenAttribution]


class ModelSwitchRequest(BaseModel):
    model_type: str = Field(..., pattern="^(hybrid|roberta|tfidf|distilbert|baseline)$")


class ReportPDFRequest(BaseModel):
    text: str
    prediction: str
    confidence: float
    probabilities: Dict[str, float] = Field(default_factory=dict)
    risk_score: float
    risk_level: str
    recommendation: str
    sentiment: str = "Neutral"
    emotions: Dict[str, float] = Field(default_factory=dict)


def _sanitize_pdf_text(value: str) -> str:
    """Ensures text is latin-1 compatible for standard FPDF Helvetica/Arial fonts."""
    return str(value).encode("latin-1", "replace").decode("latin-1")


def save_patient_log(text: str, result: dict, patient: Optional[str] = None) -> None:
    """Thread-safe atomic append to outputs/patient_logs.json (runs in background)."""
    os.makedirs("outputs", exist_ok=True)
    log_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "patient": patient or "Anonymous",
        "text": text,
        "prediction": result.get("prediction"),
        "confidence": float(result.get("confidence", 0.0)),
        "risk_score": float(result.get("risk_score", 0.0)),
        "risk_level": result.get("risk_level"),
        "traffic_light": result.get("traffic_light"),
        "sentiment": result.get("sentiment"),
        "recommendation": result.get("recommendation"),
        "emotions": result.get("emotions", {}),
    }

    with _log_lock:
        logs: List[dict] = []
        if os.path.exists(_LOG_PATH):
            try:
                with open(_LOG_PATH, "r", encoding="utf-8") as f:
                    logs = json.load(f)
            except Exception:
                logs = []

        logs.insert(0, log_entry)
        tmp_path = f"{_LOG_PATH}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(logs, f, indent=2)
        os.replace(tmp_path, _LOG_PATH)


@app.get("/")
def read_root():
    pred = get_predictor()
    return {
        "service": "Mental Health Diagnostics Engine",
        "version": "1.1.0",
        "supported_classes": ["Normal", "Depression", "Anxiety", "Suicidal"],
        "hybrid_roberta_weight": getattr(pred, "hybrid_weight", None),
        "active_model_type": pred.model_type,
        "inference_backend": pred.backend,
    }


@app.post("/predict", response_model=PredictionResponse)
def get_prediction(payload: PredictionRequest, background_tasks: BackgroundTasks):
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Input text parameter cannot be empty.")

    try:
        pred = get_predictor()
        prediction_results = pred.predict(payload.text)
        # Write log asynchronously after returning response so disk I/O never slows inference
        if (payload.source or "patient") != "clinician":
            background_tasks.add_task(save_patient_log, payload.text, prediction_results, payload.patient)
        return prediction_results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference pipeline execution error: {str(e)}")


@app.post("/predict/batch", response_model=BatchPredictionResponse)
def get_batch_predictions(payload: BatchPredictionRequest):
    try:
        pred = get_predictor()
        results = pred.predict_batch(payload.texts)
        return {"results": results, "count": len(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch inference execution error: {str(e)}")


@app.post("/explain", response_model=ExplainResponse)
def explain_prediction(payload: PredictionRequest):
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="Input text parameter cannot be empty.")

    try:
        pred = get_predictor()
        exp = get_explainer()
        base = pred.predict(payload.text)
        attributions = exp.explain_text(payload.text)
        return {
            "prediction": base["prediction"],
            "confidence": base["confidence"],
            "probabilities": base["probabilities"],
            "attributions": [{"word": w, "score": float(s)} for w, s in attributions],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Explainability pipeline error: {str(e)}")


@app.get("/logs")
def get_patient_logs():
    with _log_lock:
        if not os.path.exists(_LOG_PATH):
            return []
        try:
            with open(_LOG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error reading logs: {str(e)}")


@app.get("/benchmarks")
def get_benchmarks():
    if not os.path.exists(_BENCHMARKS_PATH):
        return []
    with open(_BENCHMARKS_PATH, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@app.get("/artifacts/{filename}")
def get_artifact(filename: str):
    """Serves generated PNG visualization charts safely from outputs/."""
    safe_name = os.path.basename(filename)
    if not safe_name.lower().endswith(".png"):
        raise HTTPException(status_code=403, detail="Only PNG visualization artifacts are served.")
    file_path = os.path.join("outputs", safe_name)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Artifact not found.")
    return FileResponse(file_path, media_type="image/png")


@app.post("/model/switch")
def switch_model(payload: ModelSwitchRequest):
    """Switches the active classification model in memory."""
    global predictor, explainer
    with _init_lock:
        instance = MentalHealthPredictor(model_type=payload.model_type)
        instance.warmup()
        predictor = instance
        explainer = TextExplainer(instance)
    return {
        "status": "switched",
        "active_model": predictor.model_type,
        "inference_backend": predictor.backend,
    }


@app.post("/predict/csv")
async def predict_csv(
    file: UploadFile = File(...),
    text_column: Optional[str] = Form(default=None),
):
    """Runs batched predictions on an uploaded CSV file and returns structured results."""
    raw = await file.read()
    try:
        decoded = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        decoded = raw.decode("latin-1", errors="replace")

    reader = csv.DictReader(io.StringIO(decoded))
    rows: List[Dict[str, Any]] = list(reader)
    if not rows or not reader.fieldnames:
        raise HTTPException(status_code=400, detail="Uploaded CSV is empty or has no header row.")

    columns = list(reader.fieldnames)
    chosen_col = text_column if text_column in columns else ("text" if "text" in columns else columns[0])
    texts = [str(r.get(chosen_col, "")) for r in rows]

    pred = get_predictor()
    results = pred.predict_batch(texts)

    enriched_rows = []
    class_counts: Dict[str, int] = {"Normal": 0, "Depression": 0, "Anxiety": 0, "Suicidal": 0}
    for row, res in zip(rows, results):
        row_copy = dict(row)
        row_copy["predicted_status"] = res["prediction"]
        row_copy["confidence"] = round(float(res["confidence"]), 4)
        row_copy["risk_score"] = round(float(res["risk_score"]), 1)
        row_copy["risk_level"] = res["risk_level"]
        enriched_rows.append(row_copy)
        class_counts[res["prediction"]] = class_counts.get(res["prediction"], 0) + 1

    return {
        "columns": columns,
        "text_column": chosen_col,
        "count": len(enriched_rows),
        "class_counts": class_counts,
        "rows": enriched_rows,
    }


@app.post("/report/pdf")
def generate_report_pdf(payload: ReportPDFRequest):
    """Generates a clinical screening PDF report in memory and streams it back."""
    from fpdf import FPDF

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.set_text_color(51, 102, 153)
    pdf.cell(0, 10, "Mental Health Screening & Risk Report", 0, 1, "C")
    pdf.ln(3)
    pdf.set_draw_color(51, 102, 153)
    pdf.line(10, 22, 200, 22)
    pdf.ln(4)

    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 7, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 0, 1)
    pdf.cell(0, 7, f"Sentiment Classification: {_sanitize_pdf_text(payload.sentiment.upper())}", 0, 1)
    pdf.ln(3)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Input Text Analysed:", 0, 1)
    pdf.set_font("Arial", "", 10)
    pdf.multi_cell(0, 6, _sanitize_pdf_text(payload.text))
    pdf.ln(4)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Risk Assessment Summary:", 0, 1)
    pdf.set_font("Arial", "", 10)
    pdf.cell(90, 8, f"Predicted Category: {_sanitize_pdf_text(payload.prediction)}", 1, 0)
    pdf.cell(90, 8, f"Prediction Confidence: {payload.confidence:.2%}", 1, 1)
    pdf.cell(90, 8, f"Risk Score (0-100): {payload.risk_score:.1f}", 1, 0)
    pdf.cell(90, 8, f"Threat Risk Level: {_sanitize_pdf_text(payload.risk_level)}", 1, 1)
    pdf.ln(4)

    if payload.probabilities:
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 8, "Probabilities Breakdown:", 0, 1)
        pdf.set_font("Arial", "", 10)
        for category, prob in payload.probabilities.items():
            pdf.cell(60, 6, f"{_sanitize_pdf_text(category)}:", 0, 0)
            pdf.cell(40, 6, f"{float(prob):.2%}", 0, 1)
        pdf.ln(3)

    if payload.emotions:
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 8, "Detected Emotion Distribution:", 0, 1)
        pdf.set_font("Arial", "", 10)
        for emotion, intensity in payload.emotions.items():
            pdf.cell(60, 6, f"{_sanitize_pdf_text(emotion)}:", 0, 0)
            pdf.cell(40, 6, f"{float(intensity):.2%}", 0, 1)
        pdf.ln(3)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Clinical Recommendations:", 0, 1)
    pdf.set_font("Arial", "I", 10)
    pdf.multi_cell(0, 6, _sanitize_pdf_text(payload.recommendation))

    pdf_bytes = bytes(pdf.output())
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=mental_health_report.pdf"},
    )


@app.get("/clinician", response_class=HTMLResponse)
def clinician_dashboard():
    """Serves the fast FastAPI-powered Clinician Dashboard UI."""
    template_path = os.path.join(os.path.dirname(__file__), "templates", "clinician.html")
    if not os.path.exists(template_path):
        raise HTTPException(status_code=404, detail="Clinician UI template not found.")
    with open(template_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "ready": predictor is not None,
        "active_model": predictor.model_type if predictor is not None else "initializing",
        "inference_backend": predictor.backend if predictor is not None else "initializing",
    }
