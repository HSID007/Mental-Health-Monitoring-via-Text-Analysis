import os
import joblib
import numpy as np
import pandas as pd
import torch
from typing import Dict, Any, List, Tuple
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.preprocessing import label_binarize
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    roc_auc_score,
    confusion_matrix,
    classification_report,
    roc_curve,
    precision_recall_curve,
    auc
)

from src.preprocessing import preprocess_dataframe, split_dataset
from src.dataset import MentalHealthDataset, LABEL_TO_IDX, IDX_TO_LABEL
from src.utils import (
    get_logger, 
    load_or_create_dataset, 
    plot_confusion_matrix, 
    plot_roc_curves, 
    plot_precision_recall_curves
)

logger = get_logger("evaluate")

def evaluate_baseline_lr(
    vectorizer_path: str,
    model_path: str,
    test_df: pd.DataFrame
) -> Tuple[Dict[str, Any], np.ndarray, Dict[str, Any]]:
    """Evaluates the baseline Logistic Regression model on the test dataset."""
    logger.info("Evaluating baseline Logistic Regression...")
    vectorizer = joblib.load(vectorizer_path)
    model = joblib.load(model_path)
    
    X_test = vectorizer.transform(test_df['text'])
    y_true = test_df['status'].str.lower().map(LABEL_TO_IDX).fillna(0).astype(int).values
    
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)
    
    acc = accuracy_score(y_true, y_pred)
    prec, rec, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='macro')
    
    y_true_bin = label_binarize(y_true, classes=[0, 1, 2, 3])
    roc_auc = roc_auc_score(y_true_bin, y_prob, multi_class='ovr', average='macro')
    
    cm = confusion_matrix(y_true, y_pred)
    
    metrics = {
        "Model": "Baseline LR",
        "Accuracy": acc,
        "Precision": prec,
        "Recall": rec,
        "F1-Score": f1,
        "ROC-AUC": roc_auc
    }
    
    curves = {"fpr": {}, "tpr": {}, "roc_auc": {}, "precision": {}, "recall": {}, "pr_auc": {}}
    for i in range(4):
        curves["fpr"][i], curves["tpr"][i], _ = roc_curve(y_true_bin[:, i], y_prob[:, i])
        curves["roc_auc"][i] = auc(curves["fpr"][i], curves["tpr"][i])
        
        curves["precision"][i], curves["recall"][i], _ = precision_recall_curve(y_true_bin[:, i], y_prob[:, i])
        curves["pr_auc"][i] = auc(curves["recall"][i], curves["precision"][i])
        
    return metrics, cm, curves

def evaluate_transformer(
    model_dir: str,
    test_df: pd.DataFrame,
    model_name_label: str
) -> Tuple[Dict[str, Any], np.ndarray, Dict[str, Any]]:
    """Evaluates a single fine-tuned Transformer model."""
    logger.info(f"Evaluating {model_name_label} transformer model...")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    tokenizer = AutoTokenizer.from_pretrained(model_dir)
    model = AutoModelForSequenceClassification.from_pretrained(model_dir)
    if device.type == "cuda":
        model = model.to(device)
    model.eval()
    
    texts = test_df['text'].tolist()
    y_true = test_df['status'].str.lower().map(LABEL_TO_IDX).fillna(0).astype(int).values
    
    all_probs = []
    all_preds = []
    
    with torch.no_grad():
        for i in range(0, len(texts), 8):
            batch_texts = texts[i:i+8]
            encoding = tokenizer(
                batch_texts,
                padding=True,
                truncation=True,
                max_length=256,
                return_tensors="pt"
            ).to(device)
            
            outputs = model(**encoding)
            probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()
            preds = np.argmax(probs, axis=1)
            
            all_probs.extend(probs)
            all_preds.extend(preds)
            
    all_probs = np.array(all_probs)
    all_preds = np.array(all_preds)
    
    acc = accuracy_score(y_true, all_preds)
    prec, rec, f1, _ = precision_recall_fscore_support(y_true, all_preds, average='macro')
    
    y_true_bin = label_binarize(y_true, classes=[0, 1, 2, 3])
    roc_auc = roc_auc_score(y_true_bin, all_probs, multi_class='ovr', average='macro')
    
    cm = confusion_matrix(y_true, all_preds)
    
    metrics = {
        "Model": model_name_label,
        "Accuracy": acc,
        "Precision": prec,
        "Recall": rec,
        "F1-Score": f1,
        "ROC-AUC": roc_auc
    }
    
    curves = {"fpr": {}, "tpr": {}, "roc_auc": {}, "precision": {}, "recall": {}, "pr_auc": {}}
    for i in range(4):
        curves["fpr"][i], curves["tpr"][i], _ = roc_curve(y_true_bin[:, i], all_probs[:, i])
        curves["roc_auc"][i] = auc(curves["fpr"][i], curves["tpr"][i])
        
        curves["precision"][i], curves["recall"][i], _ = precision_recall_curve(y_true_bin[:, i], all_probs[:, i])
        curves["pr_auc"][i] = auc(curves["recall"][i], curves["precision"][i])
        
    return metrics, cm, curves

def evaluate_ensemble(
    ensemble_dirs: List[str],
    test_df: pd.DataFrame,
    model_name_label: str = "RoBERTa 5-Fold Ensemble"
) -> Tuple[Dict[str, Any], np.ndarray, Dict[str, Any]]:
    """Evaluates a 5-Fold Ensemble model by soft-voting across fold predictions."""
    logger.info(f"Evaluating {model_name_label}...")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    tokenizer = AutoTokenizer.from_pretrained(ensemble_dirs[0])
    models = []
    for d in ensemble_dirs:
        m = AutoModelForSequenceClassification.from_pretrained(d)
        if device.type == "cuda":
            m = m.to(device)
        m.eval()
        models.append(m)
        
    texts = test_df['text'].tolist()
    y_true = test_df['status'].str.lower().map(LABEL_TO_IDX).fillna(0).astype(int).values
    
    all_probs = []
    
    with torch.no_grad():
        for i in range(0, len(texts), 8):
            batch_texts = texts[i:i+8]
            encoding = tokenizer(
                batch_texts,
                padding=True,
                truncation=True,
                max_length=256,
                return_tensors="pt"
            ).to(device)
            
            batch_fold_probs = []
            for m in models:
                outputs = m(**encoding)
                probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()
                batch_fold_probs.append(probs)
                
            avg_batch_probs = np.mean(batch_fold_probs, axis=0)
            all_probs.extend(avg_batch_probs)
            
    all_probs = np.array(all_probs)
    all_preds = np.argmax(all_probs, axis=1)
    
    acc = accuracy_score(y_true, all_preds)
    prec, rec, f1, _ = precision_recall_fscore_support(y_true, all_preds, average='macro')
    y_true_bin = label_binarize(y_true, classes=[0, 1, 2, 3])
    roc_auc = roc_auc_score(y_true_bin, all_probs, multi_class='ovr', average='macro')
    cm = confusion_matrix(y_true, all_preds)
    
    metrics = {
        "Model": model_name_label,
        "Accuracy": acc,
        "Precision": prec,
        "Recall": rec,
        "F1-Score": f1,
        "ROC-AUC": roc_auc
    }
    
    curves = {"fpr": {}, "tpr": {}, "roc_auc": {}, "precision": {}, "recall": {}, "pr_auc": {}}
    for i in range(4):
        curves["fpr"][i], curves["tpr"][i], _ = roc_curve(y_true_bin[:, i], all_probs[:, i])
        curves["roc_auc"][i] = auc(curves["fpr"][i], curves["tpr"][i])
        curves["precision"][i], curves["recall"][i], _ = precision_recall_curve(y_true_bin[:, i], all_probs[:, i])
        curves["pr_auc"][i] = auc(curves["recall"][i], curves["precision"][i])
        
    return metrics, cm, curves

if __name__ == "__main__":
    logger.info("Initializing dataset for evaluation...")
    raw_df = load_or_create_dataset()
    cleaned_df = preprocess_dataframe(raw_df)
    _, _, test_df = split_dataset(cleaned_df)
    
    os.makedirs("outputs", exist_ok=True)
    results = []
    classes = list(LABEL_TO_IDX.keys())
    
    # 1. Baseline LR
    if os.path.exists("models/baseline_lr_model.joblib"):
        lr_metrics, lr_cm, lr_curves = evaluate_baseline_lr(
            "models/baseline_lr_vectorizer.joblib", 
            "models/baseline_lr_model.joblib", 
            test_df
        )
        results.append(lr_metrics)
        plot_confusion_matrix(lr_cm, classes, "outputs/baseline_lr_cm.png")
        plot_roc_curves(lr_curves["fpr"], lr_curves["tpr"], lr_curves["roc_auc"], classes, "outputs/baseline_lr_roc.png")
        plot_precision_recall_curves(lr_curves["recall"], lr_curves["precision"], lr_curves["pr_auc"], classes, "outputs/baseline_lr_pr.png")
        
    # 2. DistilBERT
    distilbert_path = "models/distilbert-base-uncased_best"
    if os.path.exists(distilbert_path):
        db_metrics, db_cm, db_curves = evaluate_transformer(distilbert_path, test_df, "DistilBERT")
        results.append(db_metrics)
        plot_confusion_matrix(db_cm, classes, "outputs/distilbert_cm.png")
        plot_roc_curves(db_curves["fpr"], db_curves["tpr"], db_curves["roc_auc"], classes, "outputs/distilbert_roc.png")
        plot_precision_recall_curves(db_curves["recall"], db_curves["precision"], db_curves["pr_auc"], classes, "outputs/distilbert_pr.png")
        
    # 3. Single RoBERTa
    roberta_path = "models/roberta-base_best"
    if os.path.exists(roberta_path):
        rob_metrics, rob_cm, rob_curves = evaluate_transformer(roberta_path, test_df, "RoBERTa-base")
        results.append(rob_metrics)
        plot_confusion_matrix(rob_cm, classes, "outputs/roberta_cm.png")
        plot_roc_curves(rob_curves["fpr"], rob_curves["tpr"], rob_curves["roc_auc"], classes, "outputs/roberta_roc.png")
        plot_precision_recall_curves(rob_curves["recall"], rob_curves["precision"], rob_curves["pr_auc"], classes, "outputs/roberta_pr.png")
        
    # 4. 5-Fold Ensemble RoBERTa
    ensemble_paths = [f"models/roberta-base_fold_{i+1}" for i in range(5)]
    if all(os.path.exists(p) for p in ensemble_paths):
        ens_metrics, ens_cm, ens_curves = evaluate_ensemble(ensemble_paths, test_df, "RoBERTa 5-Fold Ensemble")
        results.append(ens_metrics)
        plot_confusion_matrix(ens_cm, classes, "outputs/roberta_ensemble_cm.png")
        plot_roc_curves(ens_curves["fpr"], ens_curves["tpr"], ens_curves["roc_auc"], classes, "outputs/roberta_ensemble_roc.png")
        plot_precision_recall_curves(ens_curves["recall"], ens_curves["precision"], ens_curves["pr_auc"], classes, "outputs/roberta_ensemble_pr.png")

    if results:
        comparison_df = pd.DataFrame(results)
        comparison_df.to_csv("outputs/model_comparison.csv", index=False)
        logger.info("\n--- Model Performance Comparison ---")
        logger.info(f"\n{comparison_df.to_string()}")
    else:
        logger.warning("No models found for evaluation. Execute training first.")
