@echo off
echo Starting Mentalysis Platform Servers...
echo =========================================

set USE_TF=0
set USE_FLAX=0
set TRANSFORMERS_NO_ADVISORY_WARNINGS=1
set TOKENIZERS_PARALLELISM=true

echo 1. Starting FastAPI Server (API + Clinician Dashboard on Port 8000)...
start "FastAPI Backend & Clinician" cmd /k "set USE_TF=0&& set USE_FLAX=0&& python -m uvicorn src.api:app --host 0.0.0.0 --port 8000 --workers 1"

echo 2. Starting React Patient Dashboard (Port 5173)...
cd patient-dashboard
start "Patient Dashboard" cmd /k "npm run dev"
cd ..

echo =========================================
echo All servers have been launched in separate windows!
echo - Clinician Dashboard (FastAPI): http://localhost:8000/clinician
echo - FastAPI Swagger Docs:          http://localhost:8000/docs
echo - Patient Dashboard (React):     http://localhost:5173
