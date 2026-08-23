import os
import argparse
import joblib
from typing import Dict, Any, Tuple, List
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torch.utils.tensorboard import SummaryWriter
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    get_linear_schedule_with_warmup
)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold

from src.preprocessing import preprocess_dataframe, split_dataset, augment_dataframe
from src.dataset import MentalHealthDataset, LABEL_TO_IDX, IDX_TO_LABEL
from src.utils import get_logger, load_or_create_dataset, plot_curves

logger = get_logger("train")

class FocalLoss(nn.Module):
    """
    Focal Loss implementation for handling hard negative/positive samples.
    """
    def __init__(self, gamma: float = 2.0) -> None:
        super(FocalLoss, self).__init__()
        self.gamma = gamma
        self.ce = nn.CrossEntropyLoss(reduction='none')

    def forward(self, inputs: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        logpt = -self.ce(inputs, targets)
        pt = torch.exp(logpt)
        loss = -((1.0 - pt) ** self.gamma) * logpt
        return loss.mean()

def train_baseline_lr(
    train_df: pd.DataFrame, 
    val_df: pd.DataFrame, 
    test_df: pd.DataFrame
) -> Dict[str, Any]:
    """Trains a Logistic Regression baseline model with TF-IDF features."""
    logger.info("Starting baseline Logistic Regression training...")
    
    # TF-IDF Vectorization
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    
    X_train = vectorizer.fit_transform(train_df['text'])
    X_val = vectorizer.transform(val_df['text'])
    X_test = vectorizer.transform(test_df['text'])
    
    y_train = train_df['status'].str.lower().map(LABEL_TO_IDX).fillna(0).astype(int)
    y_val = val_df['status'].str.lower().map(LABEL_TO_IDX).fillna(0).astype(int)
    y_test = test_df['status'].str.lower().map(LABEL_TO_IDX).fillna(0).astype(int)
    
    # Train Logistic Regression
    clf = LogisticRegression(max_iter=1000, random_state=42, multi_class='multinomial')
    clf.fit(X_train, y_train)
    
    y_pred_val = clf.predict(X_val)
    y_pred_test = clf.predict(X_test)
    
    val_acc = accuracy_score(y_val, y_pred_val)
    test_acc = accuracy_score(y_test, y_pred_test)
    val_f1 = f1_score(y_val, y_pred_val, average='macro')
    test_f1 = f1_score(y_test, y_pred_test, average='macro')
    
    logger.info(f"Baseline LR validation accuracy: {val_acc:.4f}, F1: {val_f1:.4f}")
    logger.info(f"Baseline LR test accuracy: {test_acc:.4f}, F1: {test_f1:.4f}")
    
    os.makedirs("models", exist_ok=True)
    joblib.dump(clf, "models/baseline_lr_model.joblib")
    joblib.dump(vectorizer, "models/baseline_lr_vectorizer.joblib")
    logger.info("Baseline Logistic Regression saved to models/")
    
    return {
        "model_type": "Logistic Regression Baseline",
        "val_accuracy": val_acc,
        "test_accuracy": test_acc,
        "val_f1": val_f1,
        "test_f1": test_f1,
        "report": classification_report(y_test, y_pred_test, target_names=list(LABEL_TO_IDX.keys()), output_dict=True)
    }

def train_transformer(
    model_name: str,
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    epochs: int = 5,
    batch_size: int = 8,
    lr: float = 2e-5,
    max_len: int = 256,
    patience: int = 4,
    save_path: str = None,
    use_focal_loss: bool = True
) -> str:
    """Trains a Transformer model with AMP, Focal Loss, Early Stopping, and Scheduler."""
    logger.info(f"Setting up training for {model_name}...")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Using training device: {device}")
    
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    
    # Augment training split to increase dataset size and generalization
    logger.info(f"Pre-augmentation training split size: {len(train_df)}")
    aug_train_df = augment_dataframe(train_df, multiplier=2)
    logger.info(f"Post-augmentation training split size: {len(aug_train_df)}")
    
    train_dataset = MentalHealthDataset(aug_train_df['text'].tolist(), aug_train_df['status'].tolist(), tokenizer, max_len)
    val_dataset = MentalHealthDataset(val_df['text'].tolist(), val_df['status'].tolist(), tokenizer, max_len)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    
    model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=4)
    model.to(device)
    
    criterion = FocalLoss(gamma=2.0) if use_focal_loss else None
    
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    total_steps = len(train_loader) * epochs
    scheduler = get_linear_schedule_with_warmup(
        optimizer,
        num_warmup_steps=int(0.1 * total_steps),
        num_training_steps=total_steps
    )
    
    use_amp = (device.type == "cuda")
    scaler = torch.cuda.amp.GradScaler(enabled=use_amp)
    
    writer_dir = f"runs/{model_name.replace('/', '_')}"
    writer = SummaryWriter(log_dir=writer_dir)
    
    best_val_loss = float("inf")
    best_model_path = save_path if save_path else f"models/{model_name.replace('/', '_')}_best"
    epochs_no_improve = 0
    
    train_losses_history = []
    val_losses_history = []
    val_accs_history = []
    
    for epoch in range(epochs):
        logger.info(f"--- Epoch {epoch+1}/{epochs} ---")
        model.train()
        total_train_loss = 0
        train_preds = []
        train_targets = []
        
        for step, batch in enumerate(train_loader):
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)
            
            optimizer.zero_grad()
            
            with torch.cuda.amp.autocast(enabled=use_amp):
                outputs = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
                loss = criterion(outputs.logits, labels) if criterion else outputs.loss
            
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()
            
            total_train_loss += loss.item()
            
            preds = torch.argmax(outputs.logits, dim=1).detach().cpu().numpy()
            train_preds.extend(preds)
            train_targets.extend(labels.cpu().numpy())
            
            if (step + 1) % 20 == 0:
                logger.info(f"Epoch {epoch+1} - Step {step+1}/{len(train_loader)} - Batch Loss: {loss.item():.4f}")
                
        avg_train_loss = total_train_loss / len(train_loader)
        train_losses_history.append(avg_train_loss)
        train_accuracy = accuracy_score(train_targets, train_preds)
        
        model.eval()
        total_val_loss = 0
        val_preds = []
        val_targets = []
        
        with torch.no_grad():
            for batch in val_loader:
                input_ids = batch["input_ids"].to(device)
                attention_mask = batch["attention_mask"].to(device)
                labels = batch["labels"].to(device)
                
                outputs = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
                v_loss = criterion(outputs.logits, labels) if criterion else outputs.loss
                total_val_loss += v_loss.item()
                
                preds = torch.argmax(outputs.logits, dim=1).cpu().numpy()
                val_preds.extend(preds)
                val_targets.extend(labels.cpu().numpy())
                
        avg_val_loss = total_val_loss / len(val_loader)
        val_losses_history.append(avg_val_loss)
        
        val_accuracy = accuracy_score(val_targets, val_preds)
        val_accs_history.append(val_accuracy)
        
        writer.add_scalar("Loss/Train", avg_train_loss, epoch)
        writer.add_scalar("Loss/Validation", avg_val_loss, epoch)
        writer.add_scalar("Accuracy/Validation", val_accuracy, epoch)
        writer.add_scalar("Accuracy/Train", train_accuracy, epoch)
        
        logger.info(
            f"Epoch {epoch+1} summary: Train Loss: {avg_train_loss:.4f} | Train Acc: {train_accuracy:.4f} | "
            f"Val Loss: {avg_val_loss:.4f} | Val Acc: {val_accuracy:.4f}"
        )
        
        if avg_val_loss < best_val_loss:
            best_val_loss = avg_val_loss
            epochs_no_improve = 0
            os.makedirs(best_model_path, exist_ok=True)
            model.save_pretrained(best_model_path)
            tokenizer.save_pretrained(best_model_path)
            logger.info(f"New best validation loss achieved. Model saved to {best_model_path}")
        else:
            epochs_no_improve += 1
            if epochs_no_improve >= patience:
                logger.warning(f"Early stopping triggered at epoch {epoch+1} due to no validation improvement.")
                break
                
    writer.close()
    plot_curves(train_losses_history, val_losses_history, val_accs_history, f"outputs/{model_name.replace('/', '_')}")
    return best_model_path

def train_ensemble(
    model_name: str,
    train_val_df: pd.DataFrame,
    n_splits: int = 5,
    epochs: int = 5,
    batch_size: int = 8
) -> List[str]:
    """
    Trains a 5-Fold Stratified K-Fold ensemble of Transformer models.
    """
    logger.info(f"Starting {n_splits}-Fold Stratified K-Fold Ensemble training for {model_name}...")
    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    saved_paths = []
    
    for fold, (train_idx, val_idx) in enumerate(skf.split(train_val_df, train_val_df['status'])):
        logger.info(f"\n======== Training Fold {fold+1}/{n_splits} ========")
        fold_train_df = train_val_df.iloc[train_idx].copy()
        fold_val_df = train_val_df.iloc[val_idx].copy()
        
        fold_save_path = f"models/{model_name.replace('/', '_')}_fold_{fold+1}"
        
        train_transformer(
            model_name=model_name,
            train_df=fold_train_df,
            val_df=fold_val_df,
            epochs=epochs,
            batch_size=batch_size,
            save_path=fold_save_path,
            use_focal_loss=True
        )
        saved_paths.append(fold_save_path)
        
    # Also copy Fold 1 to default best model path for single-model backward compatibility
    import shutil
    best_default_path = f"models/{model_name.replace('/', '_')}_best"
    if os.path.exists(saved_paths[0]):
        if os.path.exists(best_default_path):
            shutil.rmtree(best_default_path)
        shutil.copytree(saved_paths[0], best_default_path)
        
    return saved_paths

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Models for Mental Health Text Classification")
    parser.add_argument("--epochs", type=int, default=5, help="Number of training epochs")
    parser.add_argument("--batch_size", type=int, default=8, help="Batch size")
    parser.add_argument("--model", type=str, default="roberta", choices=["all", "roberta", "distilbert", "baseline"], help="Which model to train")
    parser.add_argument("--ensemble", action="store_true", help="Run 5-Fold Stratified K-Fold ensemble training")
    args = parser.parse_args()
    
    logger.info("Initializing dataset preparation...")
    raw_df = load_or_create_dataset()
    cleaned_df = preprocess_dataframe(raw_df)
    train_df, val_df, test_df = split_dataset(cleaned_df)
    
    logger.info(f"Dataset split size - Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
    
    # 1. Baseline LR
    if args.model in ["all", "baseline"]:
        train_baseline_lr(train_df, val_df, test_df)
    
    # 2. DistilBERT
    if args.model in ["all", "distilbert"]:
        train_transformer(
            model_name="distilbert-base-uncased",
            train_df=train_df,
            val_df=val_df,
            epochs=args.epochs,
            batch_size=args.batch_size
        )
    
    # 3. RoBERTa-base (Ensemble or Single)
    if args.model in ["all", "roberta"]:
        if args.ensemble:
            train_val_df = pd.concat([train_df, val_df], ignore_index=True)
            train_ensemble(
                model_name="roberta-base",
                train_val_df=train_val_df,
                n_splits=5,
                epochs=args.epochs,
                batch_size=args.batch_size
            )
        else:
            train_transformer(
                model_name="roberta-base",
                train_df=train_df,
                val_df=val_df,
                epochs=args.epochs,
                batch_size=args.batch_size
            )
            
    logger.info("Training pipeline execution finished successfully.")
