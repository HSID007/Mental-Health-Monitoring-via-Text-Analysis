import os
import joblib
import numpy as np
import torch
from typing import Dict, Any, Tuple, List
from transformers import AutoTokenizer, AutoModelForSequenceClassification

from src.preprocessing import clean_text
from src.dataset import LABEL_TO_IDX, IDX_TO_LABEL
from src.utils import get_logger

logger = get_logger("predict")

class MentalHealthPredictor:
    """
    Production-grade predictor that loads trained single or 5-Fold ensemble models
    and performs evaluation, emotion analysis, and risk scoring.
    """
    def __init__(self, model_type: str = "roberta") -> None:
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model_type = model_type
        self.model = None
        self.tokenizer = None
        self.ensemble_models = []
        self.vectorizer = None
        self.baseline_model = None
        
        self.load_model()
        
    def load_model(self) -> None:
        """Loads the selected model weights from disk."""
        roberta_path = "models/roberta-base_best"
        distilbert_path = "models/distilbert-base-uncased_best"
        baseline_model_path = "models/baseline_lr_model.joblib"
        baseline_vect_path = "models/baseline_lr_vectorizer.joblib"
        
        # Check for 5-Fold Ensemble
        ensemble_paths = [f"models/roberta-base_fold_{i+1}" for i in range(5)]
        if self.model_type == "roberta" and all(os.path.exists(p) for p in ensemble_paths):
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
            
        # Single RoBERTa
        elif self.model_type == "roberta" and os.path.exists(roberta_path):
            logger.info(f"Loading single RoBERTa model from {roberta_path}")
            self.tokenizer = AutoTokenizer.from_pretrained(roberta_path)
            self.model = AutoModelForSequenceClassification.from_pretrained(roberta_path)
            if self.device.type == "cuda":
                self.model = self.model.to(self.device)
            self.model.eval()
            
        # DistilBERT fallback
        elif (self.model_type == "distilbert" or self.model is None) and os.path.exists(distilbert_path):
            logger.info(f"Loading DistilBERT model from {distilbert_path}")
            self.tokenizer = AutoTokenizer.from_pretrained(distilbert_path)
            self.model = AutoModelForSequenceClassification.from_pretrained(distilbert_path)
            if self.device.type == "cuda":
                self.model = self.model.to(self.device)
            self.model.eval()
            self.model_type = "distilbert"
            
        # Baseline LR fallback
        else:
            logger.info("No transformer models found. Loading Logistic Regression baseline...")
            if os.path.exists(baseline_model_path) and os.path.exists(baseline_vect_path):
                self.baseline_model = joblib.load(baseline_model_path)
                self.vectorizer = joblib.load(baseline_vect_path)
                self.model_type = "baseline"
            else:
                logger.warning("No pre-trained baseline model found. Predictions will be mocked until training is completed.")
                self.model_type = "mock"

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
        else: # normal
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
        return {k: v / total for k, v in emotions.items()}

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
        else: # suicidal
            risk_score = 75.0 + (confidence * 25.0)
            risk_level = "Critical Risk"
            color = "Red"
            recommendation = (
                "CRITICAL WARNING: The text indicates signs of self-harm or severe crisis. Please reach out to emergency resources or a local crisis line immediately. "
                "Support is available 24/7. National Suicide Prevention Lifeline: 988 (US), or contact emergency services."
            )
            
        return risk_score, risk_level, color, recommendation

    def predict(self, text: str) -> Dict[str, Any]:
        """Runs predictions on the input text and collects details."""
        cleaned = clean_text(text)
        if not cleaned:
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

        probabilities = [0.25, 0.25, 0.25, 0.25]
        
        # 5-Fold Ensemble Prediction
        if self.ensemble_models:
            encoding = self.tokenizer(
                cleaned,
                truncation=True,
                max_length=256,
                return_tensors="pt"
            ).to(self.device)
            
            all_fold_probs = []
            with torch.no_grad():
                for m in self.ensemble_models:
                    outputs = m(**encoding)
                    probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()[0]
                    all_fold_probs.append(probs)
                    
            avg_probs = np.mean(all_fold_probs, axis=0)
            probabilities = avg_probs.tolist()
            
        # Single Transformer Model Prediction
        elif self.model_type in ["roberta", "distilbert"] and self.model is not None:
            encoding = self.tokenizer(
                cleaned,
                truncation=True,
                max_length=256,
                return_tensors="pt"
            ).to(self.device)
            
            with torch.no_grad():
                outputs = self.model(**encoding)
                probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()[0]
                probabilities = probs.tolist()
                
        elif self.model_type == "baseline" and self.baseline_model is not None:
            features = self.vectorizer.transform([cleaned])
            probs = self.baseline_model.predict_proba(features)[0]
            probabilities = probs.tolist()
            
        elif self.model_type == "mock":
            text_lower = cleaned.lower()
            if any(w in text_lower for w in ["suicide", "end it", "kill myself", "want to die"]):
                probabilities = [0.05, 0.15, 0.10, 0.70]
            elif any(w in text_lower for w in ["depressed", "empty", "lonely", "sad", "hopeless"]):
                probabilities = [0.10, 0.65, 0.15, 0.10]
            elif any(w in text_lower for w in ["anxious", "panic", "worried", "heart racing"]):
                probabilities = [0.10, 0.15, 0.65, 0.10]
            else:
                probabilities = [0.70, 0.10, 0.10, 0.10]
                
        class_idx = np.argmax(probabilities)
        pred_label_raw = IDX_TO_LABEL[class_idx]
        pred_label = pred_label_raw.capitalize()
        confidence = probabilities[class_idx]
        
        prob_dict = {
            "Normal": probabilities[0],
            "Depression": probabilities[1],
            "Anxiety": probabilities[2],
            "Suicidal": probabilities[3]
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
