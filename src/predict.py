import os

# Disable unused ML backends before importing transformers to prevent slow TensorFlow/Flax auto-imports
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("USE_FLAX", "0")
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "true")

import logging
import threading
from typing import Dict, Any, Tuple, List
import numpy as np
import torch

from src.preprocessing import clean_text

try:
    from cachetools import LRUCache
except ImportError:
    LRUCache = None

LABEL_TO_IDX = {
    "normal": 0,
    "depression": 1,
    "anxiety": 2,
    "suicidal": 3
}

IDX_TO_LABEL = {v: k for k, v in LABEL_TO_IDX.items()}


def _get_logger(name: str) -> logging.Logger:
    """Lightweight logger that avoids importing matplotlib/seaborn/pandas at API startup."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        ch = logging.StreamHandler()
        ch.setFormatter(formatter)
        logger.addHandler(ch)
        os.makedirs("outputs", exist_ok=True)
        fh = logging.FileHandler(os.path.join("outputs", "pipeline.log"))
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    return logger


logger = _get_logger("predict")


class MentalHealthPredictor:
    """
    Production-grade predictor that loads trained single, 5-Fold ensemble, or ONNX models
    and performs fast batched inference, caching, emotion analysis, and risk scoring.
    """

    def __init__(self, model_type: str = "roberta", cache_size: int = 256) -> None:
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model_type = model_type
        self.model = None
        self.tokenizer = None
        self.ort_session = None
        self.ort_tokenizer = None
        self.backend = "none"
        self.ensemble_models = []
        self.vectorizer = None
        self.baseline_model = None
        self._cache_lock = threading.Lock()
        self._cache = LRUCache(maxsize=cache_size) if LRUCache is not None else {}
        self._cache_max_size = cache_size

        self.load_model()

    def _try_load_onnx(self, model_dir: str) -> bool:
        """Attempts to load an exported ONNX Runtime model for fast CPU inference."""
        onnx_path = os.path.join(model_dir, "model.onnx")
        tok_path = os.path.join(model_dir, "tokenizer.json")
        if not (os.path.exists(onnx_path) and os.path.exists(tok_path)):
            return False

        try:
            import onnxruntime as ort
            from tokenizers import Tokenizer

            sess_opts = ort.SessionOptions()
            sess_opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
            sess_opts.intra_op_num_threads = max(1, os.cpu_count() or 1)
            self.ort_session = ort.InferenceSession(
                onnx_path,
                sess_options=sess_opts,
                providers=["CPUExecutionProvider"]
            )
            tok = Tokenizer.from_file(tok_path)
            tok.no_padding()
            tok.enable_truncation(max_length=256)
            self.ort_tokenizer = tok
            self.backend = "onnx"
            logger.info(f"Loaded ONNX Runtime model from {onnx_path}")
            return True
        except Exception as exc:
            logger.warning(f"Failed to load ONNX model from {onnx_path}, falling back to PyTorch: {exc}")
            self.ort_session = None
            self.ort_tokenizer = None
            return False

    def _load_tfidf(self) -> bool:
        """Loads the multi-dataset TF-IDF model produced by src/train_hybrid.py."""
        path = "models/enhanced_tfidf.joblib"
        if not os.path.exists(path):
            return False
        try:
            import json
            import joblib
            import src.train_hybrid  # noqa: F401  (registers TfidfEnsemble for unpickling)
            self.tfidf_model = joblib.load(path)
            cfg_path = "models/hybrid_config.json"
            if os.path.exists(cfg_path):
                with open(cfg_path) as f:
                    self.hybrid_weight = float(json.load(f).get("roberta_weight", 0.5))
            return True
        except Exception as exc:
            logger.warning(f"Could not load TF-IDF model: {exc}")
            self.tfidf_model = None
            return False

    def load_model(self) -> None:
        """Loads the selected model weights from disk."""
        self.tfidf_model = None
        self.hybrid_weight = 0.5
        if self.model_type in ("hybrid", "tfidf"):
            if not self._load_tfidf():
                logger.warning("Enhanced TF-IDF model missing; falling back to RoBERTa.")
                self.model_type = "roberta"
            elif self.model_type == "tfidf":
                self.backend = "sklearn"
                return
            elif self.hybrid_weight <= 0.0:
                self.model_type = "tfidf"
                self.backend = "sklearn"
                return
        hybrid = self.model_type == "hybrid"
        if hybrid:
            self.model_type = "roberta"
        self._load_core()
        if hybrid and self.model_type == "roberta":
            self.model_type = "hybrid"
            self.backend = f"{self.backend}+tfidf"

    def _load_core(self) -> None:
        roberta_path = "models/roberta-base_best"
        distilbert_path = "models/distilbert-base-uncased_best"
        baseline_model_path = "models/baseline_lr_model.joblib"
        baseline_vect_path = "models/baseline_lr_vectorizer.joblib"

        # Prefer ONNX Runtime when available on CPU for fast startup and inference
        if self.device.type == "cpu":
            if self.model_type == "roberta" and self._try_load_onnx(roberta_path):
                return
            if self.model_type == "distilbert" and self._try_load_onnx(distilbert_path):
                return

        # Check for 5-Fold Ensemble
        ensemble_paths = [f"models/roberta-base_fold_{i+1}" for i in range(5)]
        if self.model_type == "roberta" and all(os.path.exists(p) for p in ensemble_paths):
            from transformers import AutoTokenizer, AutoModelForSequenceClassification
            logger.info("Loading 5-Fold Stratified RoBERTa Ensemble models...")
            self.tokenizer = AutoTokenizer.from_pretrained(ensemble_paths[0])
            self.ensemble_models = []
            for p in ensemble_paths:
                m = AutoModelForSequenceClassification.from_pretrained(p)
                if self.device.type == "cuda":
                    m = m.to(self.device)
                m.eval()
                self.ensemble_models.append(m)
            self.model = self.ensemble_models[0]
            self.backend = "pytorch-ensemble"

        # Single RoBERTa
        elif self.model_type == "roberta" and os.path.exists(roberta_path):
            from transformers import AutoTokenizer, AutoModelForSequenceClassification
            logger.info(f"Loading single RoBERTa model from {roberta_path}")
            self.tokenizer = AutoTokenizer.from_pretrained(roberta_path)
            self.model = AutoModelForSequenceClassification.from_pretrained(roberta_path)
            if self.device.type == "cuda":
                self.model = self.model.to(self.device)
            self.model.eval()
            self.backend = "pytorch"

        # DistilBERT fallback
        elif (self.model_type == "distilbert" or self.model is None) and os.path.exists(distilbert_path):
            from transformers import AutoTokenizer, AutoModelForSequenceClassification
            logger.info(f"Loading DistilBERT model from {distilbert_path}")
            self.tokenizer = AutoTokenizer.from_pretrained(distilbert_path)
            self.model = AutoModelForSequenceClassification.from_pretrained(distilbert_path)
            if self.device.type == "cuda":
                self.model = self.model.to(self.device)
            self.model.eval()
            self.model_type = "distilbert"
            self.backend = "pytorch"

        # Baseline LR fallback
        else:
            logger.info("No transformer models found. Loading Logistic Regression baseline...")
            if os.path.exists(baseline_model_path) and os.path.exists(baseline_vect_path):
                import joblib
                self.baseline_model = joblib.load(baseline_model_path)
                self.vectorizer = joblib.load(baseline_vect_path)
                self.model_type = "baseline"
                self.backend = "sklearn"
            else:
                logger.warning("No pre-trained baseline model found. Predictions will be mocked until training is completed.")
                self.model_type = "mock"
                self.backend = "mock"

    def warmup(self) -> None:
        """Runs a single dummy forward pass to eliminate first-request cold-start latency."""
        if self.backend != "mock":
            self._infer_probabilities_batch(["I am feeling calm and steady today."], batch_size=1)
            logger.info(f"Warmup complete for {self.model_type} ({self.backend}).")

    def analyze_sentiment(self, text: str) -> str:
        """Determines the overall sentiment of the text (Positive, Neutral, Negative)."""
        text_lower = text.lower()
        negative_words = {"sad", "empty", "lonely", "hate", "pain", "hurt", "bad", "cry", "fear", "anxious", "worry", "kill", "die", "worst", "fail"}
        positive_words = {"happy", "joy", "good", "great", "peace", "love", "excite", "nice", "fine", "helpful", "laugh", "smile", "better"}

        neg_count = sum(1 for w in negative_words if w in text_lower)
        pos_count = sum(1 for w in positive_words if w in text_lower)

        if neg_count > pos_count:
            return "Negative"
        elif pos_count > neg_count:
            return "Positive"
        else:
            return "Neutral"

    def detect_emotions(self, text: str, pred_class: str) -> Dict[str, float]:
        """Calculates secondary emotion breakdown based on keywords and model predictions."""
        text_lower = text.lower()
        emotions = {"Sadness": 0.1, "Fear/Anxiety": 0.1, "Anger": 0.1, "Joy": 0.1, "Surprise": 0.1}

        if pred_class == "depression":
            emotions["Sadness"] += 0.5
            emotions["Fear/Anxiety"] += 0.1
        elif pred_class == "anxiety":
            emotions["Fear/Anxiety"] += 0.6
        elif pred_class == "suicidal":
            emotions["Sadness"] += 0.4
            emotions["Fear/Anxiety"] += 0.3
            emotions["Anger"] += 0.1
        else:  # normal
            emotions["Joy"] += 0.5
            emotions["Surprise"] += 0.1

        if any(w in text_lower for w in ["sad", "cry", "depressed", "empty", "lonely", "tears"]):
            emotions["Sadness"] += 0.2
        if any(w in text_lower for w in ["anxious", "scared", "fear", "panic", "worry", "racing"]):
            emotions["Fear/Anxiety"] += 0.2
        if any(w in text_lower for w in ["angry", "mad", "hate", "annoyed", "frustrated"]):
            emotions["Anger"] += 0.2
        if any(w in text_lower for w in ["happy", "glad", "excited", "peace", "smile"]):
            emotions["Joy"] += 0.2

        total = sum(emotions.values())
        return {k: float(v / total) for k, v in emotions.items()}

    def get_risk_details(self, category: str, confidence: float) -> Tuple[float, str, str, str]:
        """Determines risk metrics and recommendations."""
        category = category.lower()

        if category == "normal":
            risk_score = confidence * 25.0
            risk_level = "Low Risk"
            color = "Green"
            recommendation = (
                "Continue engaging in healthy lifestyle habits, mindfulness, and maintaining a solid social network. "
                "No immediate clinical attention is indicated based on this text assessment."
            )
        elif category == "anxiety":
            risk_score = 25.0 + (confidence * 25.0)
            risk_level = "Moderate Risk"
            color = "Yellow"
            recommendation = (
                "You may be experiencing mild to moderate anxiety symptoms. Consider talking to a trusted friend or "
                "counselor, practicing breathing techniques, and monitoring your anxiety. If it persists, seek professional advice."
            )
        elif category == "depression":
            risk_score = 50.0 + (confidence * 25.0)
            risk_level = "High Risk"
            color = "Orange"
            recommendation = (
                "Early indicators of emotional distress and potential depression detected. We strongly suggest discussing "
                "these feelings with a healthcare professional or primary care physician to perform a formal clinical evaluation."
            )
        else:  # suicidal
            risk_score = 75.0 + (confidence * 25.0)
            risk_level = "Critical Risk"
            color = "Red"
            recommendation = (
                "CRITICAL WARNING: The text indicates signs of self-harm or severe crisis. Please reach out to emergency resources or a local crisis line immediately. "
                "Support is available 24/7. National Suicide Prevention Lifeline: 988 (US), or contact emergency services."
            )

        return float(risk_score), risk_level, color, recommendation

    @staticmethod
    def _softmax(logits: np.ndarray) -> np.ndarray:
        shifted = logits - np.max(logits, axis=1, keepdims=True)
        exps = np.exp(shifted)
        return exps / np.sum(exps, axis=1, keepdims=True)

    def _infer_probabilities_batch(self, texts: List[str], batch_size: int = 16) -> List[List[float]]:
        """Runs batched inference and returns class probabilities as native Python floats."""
        if not texts:
            return []

        if self.model_type == "tfidf" and self.tfidf_model is not None:
            return self.tfidf_model.predict_proba(list(texts)).astype(float).tolist()

        if self.model_type == "hybrid" and self.tfidf_model is not None:
            rb = np.array(self._core_probabilities(texts, batch_size))
            tf = self.tfidf_model.predict_proba(list(texts))
            w = self.hybrid_weight
            return (w * rb + (1 - w) * tf).astype(float).tolist()

        return self._core_probabilities(texts, batch_size)

    def _core_probabilities(self, texts: List[str], batch_size: int = 16) -> List[List[float]]:
        """Transformer / baseline inference (the RoBERTa half of the hybrid)."""

        if self.ort_session is not None and self.ort_tokenizer is not None:
            all_probs: List[List[float]] = []
            pad_id = 1  # RoBERTa <pad> token id
            for start in range(0, len(texts), batch_size):
                chunk = texts[start:start + batch_size]
                encodings = self.ort_tokenizer.encode_batch(chunk)
                max_len = max(len(e.ids) for e in encodings)
                input_ids = np.full((len(chunk), max_len), pad_id, dtype=np.int64)
                attention_mask = np.zeros((len(chunk), max_len), dtype=np.int64)
                for row, enc in enumerate(encodings):
                    seq_len = len(enc.ids)
                    input_ids[row, :seq_len] = enc.ids
                    attention_mask[row, :seq_len] = enc.attention_mask
                logits = self.ort_session.run(
                    None,
                    {"input_ids": input_ids, "attention_mask": attention_mask}
                )[0]
                probs = self._softmax(logits)
                all_probs.extend(probs.astype(float).tolist())
            return all_probs

        if self.ensemble_models:
            all_probs = []
            for start in range(0, len(texts), batch_size):
                chunk = texts[start:start + batch_size]
                encoding = self.tokenizer(
                    chunk,
                    padding=True,
                    truncation=True,
                    max_length=256,
                    return_tensors="pt"
                ).to(self.device)
                with torch.inference_mode():
                    fold_probs = [
                        torch.softmax(m(**encoding).logits, dim=1).cpu().numpy()
                        for m in self.ensemble_models
                    ]
                avg_probs = np.mean(fold_probs, axis=0)
                all_probs.extend(avg_probs.astype(float).tolist())
            return all_probs

        if self.model_type in ["roberta", "distilbert", "hybrid"] and self.model is not None:
            all_probs = []
            for start in range(0, len(texts), batch_size):
                chunk = texts[start:start + batch_size]
                encoding = self.tokenizer(
                    chunk,
                    padding=True,
                    truncation=True,
                    max_length=256,
                    return_tensors="pt"
                ).to(self.device)
                with torch.inference_mode():
                    outputs = self.model(**encoding)
                    probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()
                all_probs.extend(probs.astype(float).tolist())
            return all_probs

        if self.model_type == "baseline" and self.baseline_model is not None:
            features = self.vectorizer.transform(texts)
            probs = self.baseline_model.predict_proba(features)
            return probs.astype(float).tolist()

        if self.model_type == "mock":
            mock_probs = []
            for text in texts:
                text_lower = text.lower()
                if any(w in text_lower for w in ["suicide", "end it", "kill myself", "want to die"]):
                    mock_probs.append([0.05, 0.15, 0.10, 0.70])
                elif any(w in text_lower for w in ["depressed", "empty", "lonely", "sad", "hopeless"]):
                    mock_probs.append([0.10, 0.65, 0.15, 0.10])
                elif any(w in text_lower for w in ["anxious", "panic", "worried", "heart racing"]):
                    mock_probs.append([0.10, 0.15, 0.65, 0.10])
                else:
                    mock_probs.append([0.70, 0.10, 0.10, 0.10])
            return mock_probs

        return [[0.25, 0.25, 0.25, 0.25] for _ in texts]

    def _build_result(self, cleaned: str, probabilities: List[float]) -> Dict[str, Any]:
        class_idx = int(np.argmax(probabilities))
        pred_label_raw = IDX_TO_LABEL[class_idx]
        pred_label = pred_label_raw.capitalize()
        confidence = float(probabilities[class_idx])

        prob_dict = {
            "Normal": float(probabilities[0]),
            "Depression": float(probabilities[1]),
            "Anxiety": float(probabilities[2]),
            "Suicidal": float(probabilities[3])
        }

        sentiment = self.analyze_sentiment(cleaned)
        emotions = self.detect_emotions(cleaned, pred_label_raw)
        risk_score, risk_level, color, rec = self.get_risk_details(pred_label_raw, confidence)

        return {
            "prediction": pred_label,
            "confidence": confidence,
            "probabilities": prob_dict,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "traffic_light": color,
            "sentiment": sentiment,
            "emotions": emotions,
            "recommendation": rec
        }

    @staticmethod
    def _empty_result() -> Dict[str, Any]:
        return {
            "prediction": "Normal",
            "confidence": 1.0,
            "probabilities": {"Normal": 1.0, "Depression": 0.0, "Anxiety": 0.0, "Suicidal": 0.0},
            "risk_score": 0.0,
            "risk_level": "Low Risk",
            "traffic_light": "Green",
            "sentiment": "Neutral",
            "emotions": {"Sadness": 0.0, "Fear/Anxiety": 0.0, "Anger": 0.0, "Joy": 1.0, "Surprise": 0.0},
            "recommendation": "Input text empty. No indications parsed."
        }

    def _cache_get(self, key: str):
        with self._cache_lock:
            return self._cache.get(key)

    def _cache_set(self, key: str, value: Dict[str, Any]) -> None:
        with self._cache_lock:
            if LRUCache is None and len(self._cache) >= self._cache_max_size:
                self._cache.pop(next(iter(self._cache)))
            self._cache[key] = value

    def predict(self, text: str) -> Dict[str, Any]:
        """Runs predictions on the input text (with thread-safe LRU caching)."""
        cleaned = clean_text(text)
        if not cleaned:
            return self._empty_result()

        cached = self._cache_get(cleaned)
        if cached is not None:
            return cached

        probabilities = self._infer_probabilities_batch([cleaned], batch_size=1)[0]
        result = self._build_result(cleaned, probabilities)
        self._cache_set(cleaned, result)
        return result

    def predict_batch(self, texts: List[str], batch_size: int = 16) -> List[Dict[str, Any]]:
        """Runs batched predictions across multiple texts, reusing cached results when present."""
        if not texts:
            return []

        results: List[Any] = [None] * len(texts)
        miss_indices: List[int] = []
        miss_texts: List[str] = []
        seen_misses: Dict[str, List[int]] = {}

        for idx, text in enumerate(texts):
            cleaned = clean_text(text)
            if not cleaned:
                results[idx] = self._empty_result()
                continue

            cached = self._cache_get(cleaned)
            if cached is not None:
                results[idx] = cached
                continue

            if cleaned in seen_misses:
                seen_misses[cleaned].append(idx)
            else:
                seen_misses[cleaned] = [idx]
                miss_indices.append(idx)
                miss_texts.append(cleaned)

        if miss_texts:
            batch_probs = self._infer_probabilities_batch(miss_texts, batch_size=batch_size)
            for cleaned, probs in zip(miss_texts, batch_probs):
                res = self._build_result(cleaned, probs)
                self._cache_set(cleaned, res)
                for target_idx in seen_misses[cleaned]:
                    results[target_idx] = res

        return results
