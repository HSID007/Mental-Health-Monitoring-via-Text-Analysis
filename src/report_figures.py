"""
Regenerates the evaluation figures used in the end-term report and deck
(same leakage-free split as src/train_hybrid.py).

Run:  python -m src.report_figures
"""
import os

os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("USE_FLAX", "0")

import json

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix, roc_curve, auc
from sklearn.model_selection import train_test_split

import src.train_hybrid  # noqa: F401
from src.preprocessing import clean_text
from src.train_hybrid import CLASSES, LABEL_MAP, roberta_probs

OUT = "outputs"
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 12})


def main():
    orig = pd.read_csv("dataset/mental_health.csv")
    orig["text"] = orig["text"].map(clean_text)
    orig["y"] = orig["status"].str.lower().map(LABEL_MAP)
    orig = orig[orig.text.str.len() > 0].drop_duplicates("text")
    _, temp = train_test_split(orig, test_size=0.30, stratify=orig.y, random_state=42)
    _, test = train_test_split(temp, test_size=0.50, stratify=temp.y, random_state=42)

    tf = joblib.load("models/enhanced_tfidf.joblib")
    w = json.load(open("models/hybrid_config.json"))["roberta_weight"]
    cache = os.path.join(OUT, "test_probs.npz")
    if os.path.exists(cache):
        d = np.load(cache)
        rb, tfp = d["rb"], d["tf"]
    else:
        rb, tfp = roberta_probs(test.text), tf.predict_proba(test.text)
        np.savez(cache, rb=rb, tf=tfp, y=test.y.values)
    hy = w * rb + (1 - w) * tfp
    y = test.y.values

    rep = {}
    for name, p in [("roberta", rb), ("tfidf", tfp), ("hybrid", hy)]:
        rep[name] = classification_report(y, p.argmax(1), target_names=CLASSES, output_dict=True)
        cm = confusion_matrix(y, p.argmax(1))
        fig, ax = plt.subplots(figsize=(5.2, 4.4))
        im = ax.imshow(cm, cmap="Blues")
        for i in range(4):
            for j in range(4):
                ax.text(j, i, cm[i, j], ha="center", va="center", color="white" if cm[i, j] > cm.max() / 2 else "black")
        ax.set_xticks(range(4), CLASSES, rotation=20)
        ax.set_yticks(range(4), CLASSES)
        ax.set_xlabel("Predicted")
        ax.set_ylabel("True")
        fig.colorbar(im, ax=ax, fraction=0.046)
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, f"{name}_test_cm.png"), dpi=200)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    colors = ["#16a34a", "#d97706", "#ea580c", "#dc2626"]
    for k, c in enumerate(CLASSES):
        fpr, tpr, _ = roc_curve(y == k, hy[:, k])
        ax.plot(fpr, tpr, color=colors[k], lw=2, label=f"{c} (AUC {auc(fpr, tpr):.3f})")
    ax.plot([0, 1], [0, 1], "--", color="grey", lw=1)
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate")
    ax.legend(loc="lower right", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "hybrid_roc.png"), dpi=200)
    plt.close(fig)

    bench = pd.read_csv(os.path.join(OUT, "model_comparison.csv"))
    fig, ax = plt.subplots(figsize=(7, 3.6))
    vals = bench["F1-Score"].astype(float) * 100
    bars = ax.barh(bench["Model"], vals, color=["#94a3b8", "#5eead4", "#14b8a6", "#4f46e5"])
    for b, v in zip(bars, vals):
        ax.text(v + 0.3, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center")
    ax.set_xlim(60, 82)
    ax.set_xlabel("Macro F1-score on held-out test set (%)")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "f1_comparison.png"), dpi=200)
    plt.close(fig)

    json.dump(rep, open(os.path.join(OUT, "per_class_report.json"), "w"), indent=2)
    for name in rep:
        print(name, {c: round(rep[name][c]["f1-score"], 3) for c in CLASSES})


if __name__ == "__main__":
    main()
