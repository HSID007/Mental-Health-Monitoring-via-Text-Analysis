@echo off
echo Starting Mentalysis Platform Servers...
echo =========================================

echo 1. Starting FastAPI Model Backend (Port 8000)...
start "FastAPI Backend" cmd /k "python -m uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload"

echo 2. Starting React Patient Dashboard (Port 5173)...
cd patient-dashboard
start "Patient Dashboard" cmd /k "npm run dev"
cd ..

echo 3. Starting Streamlit Clinician Dashboard (Port 8501)...
start "Clinician Dashboard" cmd /k "python -m streamlit run app.py"

echo =========================================
echo All servers have been launched in separate windows!
echo - FastAPI is on http://localhost:8000
echo - Patient Dashboard is on http://localhost:5173
echo - Clinician Dashboard is on http://localhost:8501
