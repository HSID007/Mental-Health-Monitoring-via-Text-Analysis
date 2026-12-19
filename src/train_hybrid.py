"""
Enhanced multi-dataset training (CPU-friendly, ~5-10 min).

1. Merges the original dataset (dataset/mental_health.csv) with the public Kaggle
   "Sentiment Analysis for Mental Health" corpus (dataset/external/combined_mental_health.csv).
   "Stress" posts are mapped to Anxiety; Bipolar / Personality-disorder posts are dropped.
2. Holds out a stratified 15% test split of the ORIGINAL dataset (and removes any
   duplicates of it from the extra data) so the comparison is leakage-free.
3. Trains a word + character n-gram TF-IDF Logistic Regression on the merged corpus.
4. Fuses its probabilities with the fine-tuned RoBERTa model (weight tuned on validation)
   and writes the benchmark table used by the clinician dashboard.

Run:  python -m src.train_hybrid
"""
import os

os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("USE_FLAX", "0")

import json
import time

import joblib
import numpy as np
import pandas as pd
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

from src.preprocessing import clean_text

CLASSES = ["Normal", "Depression", "Anxiety", "Suicidal"]
LABEL_MAP = {c.lower(): i for i, c in enumerate(CLASSES)}
EXTRA_MAP = {"normal": 0, "depression": 1, "anxiety": 2, "stress": 2, "suicidal": 3}


class TfidfEnsemble:
    """Word + char TF-IDF features feeding a multinomial logistic regression."""

    def __init__(self, C: float = 6.0):
        self.word = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2, max_features=250_000)
        self.char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, min_df=3,
                                    max_features=300_000)
        self.clf = LogisticRegression(C=C, max_iter=2000, class_weight="balanced")

    def _feats(self, texts, fit=False):
        if fit:
            return hstack([self.word.fit_transform(texts), self.char.fit_transform(texts)]).tocsr()
        return hstack([self.word.transform(texts), self.char.transform(texts)]).tocsr()

    def fit(self, texts, y):
        self.clf.fit(self._feats(texts, fit=True), y)
        return self

    def predict_proba(self, texts):
        return self.clf.predict_proba(self._feats(texts))


# Pickle under the importable module path even when run with `python -m src.train_hybrid`
TfidfEnsemble.__module__ = "src.train_hybrid"


def metrics(name, y, probs):
    pred = probs.argmax(1)
    return {
        "Model": name,
        "Accuracy": f"{accuracy_score(y, pred):.4f}",
        "Precision": f"{precision_score(y, pred, average='macro'):.4f}",
        "Recall": f"{recall_score(y, pred, average='macro'):.4f}",
        "F1-Score": f"{f1_score(y, pred, average='macro'):.4f}",
        "ROC-AUC": f"{roc_auc_score(y, probs, multi_class='ovr'):.4f}",
    }


def roberta_probs(texts):
    from src.predict import MentalHealthPredictor
    p = MentalHealthPredictor(model_type="roberta")
    p.ensemble_models = []  # use the single best checkpoint for speed
    return np.array(p._infer_probabilities_batch(list(texts), batch_size=32))


def main():
    t0 = time.time()
    orig = pd.read_csv("dataset/mental_health.csv")
    orig["text"] = orig["text"].map(clean_text)
    orig["y"] = orig["status"].str.lower().map(LABEL_MAP)
    orig = orig[orig.text.str.len() > 0].drop_duplicates("text")

    train_o, temp = train_test_split(orig, test_size=0.30, stratify=orig.y, random_state=42)
    val, test = train_test_split(temp, test_size=0.50, stratify=temp.y, random_state=42)

    extra = pd.read_csv("dataset/external/combined_mental_health.csv")
    extra["text"] = extra["statement"].map(clean_text)
    extra["y"] = extra["status"].str.lower().map(EXTRA_MAP)
    extra = extra.dropna(subset=["y"])
    extra = extra[extra.text.str.len() > 0]
    held_out = set(val.text) | set(test.text)
    extra = extra[~extra.text.isin(held_out)]
    extra["y"] = extra["y"].astype(int)

    train = pd.concat([train_o[["text", "y"]], extra[["text", "y"]]]).drop_duplicates("text")
    print(f"Train rows: original={len(train_o)}  merged={len(train)}  val={len(val)}  test={len(test)}")

    # Baseline: same model trained on the original data only (shows the gain from extra data)
    base = TfidfEnsemble().fit(train_o.text, train_o.y)
    enh = TfidfEnsemble().fit(train.text, train.y)
    print(f"TF-IDF models trained in {time.time() - t0:.0f}s")

    tf_val, tf_test = enh.predict_proba(val.text), enh.predict_proba(test.text)
    rows = [metrics("TF-IDF LR (original data)", test.y, base.predict_proba(test.text)),
            metrics("TF-IDF LR (multi-dataset)", test.y, tf_test)]

    print("Scoring RoBERTa on validation + test (CPU, a few minutes)...")
    rb_val, rb_test = roberta_probs(val.text), roberta_probs(test.text)
    rows.insert(0, metrics("RoBERTa-base (fine-tuned)", test.y, rb_test))

    best_w, best_f1 = 1.0, -1.0
    for w in np.linspace(0, 1, 21):
        f1 = f1_score(val.y, (w * rb_val + (1 - w) * tf_val).argmax(1), average="macro")
        if f1 > best_f1:
            best_w, best_f1 = float(w), f1
    rows.append(metrics("Hybrid RoBERTa + TF-IDF", test.y, best_w * rb_test + (1 - best_w) * tf_test))
    print(f"Best RoBERTa fusion weight: {best_w:.2f} (val macro-F1 {best_f1:.4f})")

    os.makedirs("models", exist_ok=True)
    os.makedirs("outputs", exist_ok=True)
    joblib.dump(enh, "models/enhanced_tfidf.joblib", compress=3)
    with open("models/hybrid_config.json", "w") as f:
        json.dump({"roberta_weight": best_w, "classes": CLASSES, "train_rows": int(len(train)),
                   "datasets": ["dataset/mental_health.csv", "Kaggle: Sentiment Analysis for Mental Health"]},
                  f, indent=2)
    pd.DataFrame(rows).to_csv("outputs/model_comparison.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"Done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
