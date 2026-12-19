# Mental Health Monitoring via Text Analysis

An AI-powered Mental Health Monitoring System that analyzes user-generated text (journal entries, chat logs, social media posts) to identify indicators of emotional distress using Natural Language Processing (NLP) and Deep Learning.

> [!NOTE]
> This system is designed as an assistive screening utility for researchers and mental health professionals. It is **NOT** a diagnostic tool and does not replace professional clinical advice.

---

## 🌟 Features

- **Multi-Model Support**: Compare Baseline Logistic Regression (TF-IDF), DistilBERT, and RoBERTa-base classifiers.
- **Detailed Assessments**: Outputs predicted categories: `Normal`, `Depression`, `Anxiety`, `Suicidal`.
- **Emotional & Sentiment Diagnostics**: Real-time sentiment estimation (Positive/Negative/Neutral) and secondary emotion intensity mapping.
- **Supportive Actions**: Dynamic clinical recommendation generation, numerical risk scores (0-100), and traffic light warning systems (Green, Yellow, Orange, Red).
- **Explainable AI (XAI)**: Visualizes token-level importance scores showing exactly which words triggered a classification using a perturbation-based local feature attribution engine.
- **PDF Screening Report**: Instantly download professional PDF summaries containing assessment details, probability charts, and clinical guidance.
- **Interactive UI**: Upload bulk CSV spreadsheets or write entries directly in a modern, streamlined Streamlit dashboard.
- **Production API**: Integrate the detection engine into external applications using a scalable FastAPI service.

---

## 📊 Dataset

We use the [Mental Health Text Classification Dataset on Kaggle](https://www.kaggle.com/datasets/priyangshumukherjee/mental-health-text-classification-dataset).
- **Columns**: `text` (cleaned text), `status` (target labels: Suicidal, Depression, Anxiety, Normal).
- **Fallback**: The codebase will automatically construct a synthetic high-quality fallback dataset if no Kaggle credentials are configured locally, enabling instant test executions.

---

## 📂 Project Structure

```text
├── dataset/                    # Raw and processed datasets
├── notebooks/                  # Experimental analysis notebooks
├── models/                     # Saved model binaries (.joblib, transformer folders)
├── src/                        # Core application code
│   ├── preprocessing.py        # Text sanitization and dataset splitting
│   ├── dataset.py              # PyTorch Dataset loaders
│   ├── train.py                # Multi-model training pipeline
│   ├── evaluate.py             # Computes classification performance metrics
│   ├── predict.py              # Real-time inference wrapper class
│   ├── explainability.py       # LOO Token-level feature attribution engine
│   ├── dashboard.py            # Streamlit dashboard layout components
│   ├── api.py                  # FastAPI server endpoints
│   └── utils.py                # Plotting tools and PDF generator
├── outputs/                    # Output plots (ROC, PR curves, Confusion Matrices)
├── checkpoints/                # Training run checkpoints
├── tests/                      # Automated unit tests
├── Dockerfile                  # Container orchestration specification
├── app.py                      # Streamlit application launcher
└── requirements.txt            # Package dependencies
```

---

## ⚙️ Installation & Setup

1. **Clone the Repository** (or navigate to workspace directory):
   ```bash
   cd MentalHealthMonitoring
   ```

2. **Set up Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🚀 Model Training & Evaluation

To download the dataset (or generate synthetic data), train all three models, and save verification metrics:

1. **Run Training Pipeline**:
   ```bash
   python -m src.train --epochs 2 --batch_size 8
   ```
   *Note: Adjust `--epochs` as needed. If CPU-only, keep epochs low.*

2. **Run Performance Evaluations**:
   ```bash
   python -m src.evaluate
   ```
   This will output:
   - Confusion Matrices (`outputs/roberta_cm.png`)
   - Loss & Accuracy curves
   - Multiclass ROC & PR curves (`outputs/roberta_roc.png`, etc.)
   - Metrics CSV comparisons (`outputs/model_comparison.csv`)

3. **Multi-dataset hybrid model (CPU, ~10-20 min)**:
   ```bash
   python -m src.train_hybrid
   ```
   Merges `dataset/mental_health.csv` with the public Kaggle *Sentiment Analysis for Mental Health*
   corpus (`dataset/external/combined_mental_health.csv`, ~50k posts; *Stress* mapped to Anxiety),
   trains a word + character TF-IDF logistic regression on it, and blends its probabilities with the
   fine-tuned RoBERTa model (blend weight tuned on a validation split). Test metrics are computed on a
   held-out 15% of the original dataset that is removed from all training data. The API serves this
   `hybrid` model by default (`MODEL_TYPE=roberta|tfidf|baseline` to override).

---

## 🖥️ Running the Streamlit Dashboard

To launch the web interface:
```bash
streamlit run app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 🔌 Running the FastAPI Inference Service

To start the REST API server:
```bash
uvicorn src.api:app --reload --host 0.0.0.0 --port 8000
```
- Access interactive API docs at [http://localhost:8000/docs](http://localhost:8000/docs).
- Endpoint: POST `/predict`
  - Payload: `{"text": "I feel anxious"}`

---

## 🐳 Docker Deployment

Build and run using Docker:
```bash
# Build the container
docker build -t mental-health-monitor .

# Run the Streamlit Dashboard
docker run -p 8501:8501 mental-health-monitor

# Run the FastAPI server instead (overriding CMD)
docker run -p 8000:8000 mental-health-monitor uvicorn src.api:app --host 0.0.0.0 --port 8000
```

---

## ☁️ Cloud Deployment Instructions

### 1. Streamlit Community Cloud
- Push the repository to GitHub.
- Connect your GitHub account to [Streamlit Share](https://share.streamlit.io/).
- Point to `app.py` as the main entrypoint file.

### 2. Hugging Face Spaces (Streamlit SDK)
- Create a new Space on [Hugging Face](https://huggingface.co/spaces) selecting the **Streamlit** SDK.
- Upload repository files (or configure git remote to push).
- Ensure `requirements.txt` is in the root directory.

### 3. Render
- Deploy as a **Web Service**.
- Select Docker or Python environment.
- Use start command: `streamlit run app.py --server.port $PORT` or run the FastAPI app via `uvicorn`.

---

## 🧪 Running Unit Tests

Run verification tests locally using:
```bash
pytest
```

---

## 🖥️ Running the Patient Dashboard (React + Vite)

To launch the patient-facing web interface:

1. Navigate to the `patient-dashboard` directory:
   ```bash
   cd patient-dashboard
   ```

2. Run the development server:
   ```bash
   npm run dev
   ```

3. Open [http://localhost:5173](http://localhost:5173) in your web browser.

