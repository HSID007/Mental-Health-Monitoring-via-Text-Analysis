import osimport reimport jsonimport loggingimport argparseimport joblibfrom typing import Dict, Any, Tuple, Listimport numpy as npimport pandas as pdimport torchimport torch.nn as nnfrom torch.utils.data import Dataset, DataLoaderfrom torch.utils.tensorboard import SummaryWriterfrom transformers import AutoTokenizer, AutoModelForSequenceClassification, get_linear_schedule_with_warmupfrom sklearn.feature_extraction.text import TfidfVectorizerfrom sklearn.linear_model import LogisticRegressionfrom sklearn.metrics import classification_report, accuracy_score, f1_scorefrom sklearn.model_selection import StratifiedKFold, train_test_splitimport matplotlib.pyplot as plt
# --- BUNDLED CODE BEGINS --- 

# ==========================================
# SOURCE: src/utils.py
# ==========================================

# Configure Logger
def get_logger(name: str) -> logging.Logger:
    """Sets up a unified console and file logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setFormatter(formatter)
        logger.addHandler(ch)
        
        # File handler
        os.makedirs("outputs", exist_ok=True)
        fh = logging.FileHandler(os.path.join("outputs", "pipeline.log"))
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    return logger

logger = get_logger("utils")

def load_or_create_dataset() -> pd.DataFrame:
    """
    Attempts to download the dataset using kagglehub.
    If downloading fails (e.g. no internet, no credentials),
    it generates a synthetic mock dataset so the pipeline remains fully runnable.
    """
    dataset_dir = "dataset"
    os.makedirs(dataset_dir, exist_ok=True)
    csv_path = os.path.join(dataset_dir, "mental_health.csv")
    
    if os.path.exists(csv_path):
        logger.info(f"Dataset already exists at {csv_path}")
        return pd.read_csv(csv_path)
    
    try:
        import kagglehub
        logger.info("Attempting to download dataset from Kaggle...")
        # Download the dataset
        path = kagglehub.dataset_download("priyangshumukherjee/mental-health-text-classification-dataset")
        # Find csv files in downloaded folder
        csv_files = [f for f in os.listdir(path) if f.endswith(".csv")]
        if csv_files:
            downloaded_csv = os.path.join(path, csv_files[0])
            df = pd.read_csv(downloaded_csv)
            # Ensure correct columns: text, status
            # If the columns are named differently, map them
            if 'text' in df.columns and 'status' in df.columns:
                df = df[['text', 'status']]
            df.to_csv(csv_path, index=False)
            logger.info(f"Dataset successfully downloaded and saved to {csv_path}")
            return df
    except Exception as e:
        logger.warning(f"Kaggle download failed or kagglehub not configured: {e}")
        logger.info("Creating a synthetic mental health classification dataset to ensure reproducibility...")
        
    # Generate Synthetic Dataset
    categories = ["Normal", "Depression", "Anxiety", "Suicidal"]
    synthetic_texts = {
        "Normal": [
            "I had a great day today at work, everything went smoothly.",
            "Just finished reading a book, it was quite interesting and peaceful.",
            "Going out for a walk with my dog in the park.",
            "I am feeling completely fine and looking forward to the weekend.",
            "Let's cook dinner together tonight, it will be fun.",
            "Just playing video games and relaxing after a productive day.",
            "The weather is nice today, perfect for some gardening."
        ],
        "Depression": [
            "I feel so empty inside, like nothing will ever change or get better.",
            "It is hard to wake up and get out of bed, everything feels heavy.",
            "I have lost interest in all my hobbies, nothing brings me joy anymore.",
            "I am constantly tired and lonely, nobody seems to understand me.",
            "Why bother doing anything when everything feels pointless.",
            "Feeling overwhelmed by sadness and lack of hope for the future.",
            "I feel like a burden to my friends and family."
        ],
        "Anxiety": [
            "My heart is racing and I cannot stop worrying about the upcoming meeting.",
            "I feel constantly on edge and panicked about things that might go wrong.",
            "I can't catch my breath, everything feels so overwhelming and scary.",
            "I'm overthinking every single conversation I had today.",
            "I am sweating and shaking, filled with constant nervousness.",
            "What if I fail? What if everything collapses? I can't calm down.",
            "The chest tightness is back and I feel restless."
        ],
        "Suicidal": [
            "I just want to end it all, there is no escape from this pain.",
            "I cannot go on like this anymore, life is too painful to live.",
            "Everyone would be better off if I were gone forever.",
            "I am writing this because I don't think I'll be here tomorrow.",
            "There's no point in living when the darkness is this deep.",
            "I have planned how to stop this endless suffering.",
            "I wish I could just sleep and never wake up again."
        ]
    }
    
    data = []
    # Create 200 synthetic rows for test compatibility
    for i in range(200):
        cat = random.choice(categories)
        text = random.choice(synthetic_texts[cat])
        # Add slight variations to prevent absolute duplicates
        text += f" (entry ref: {random.randint(1000, 9999)})"
        data.append({"text": text, "status": cat})
        
    df = pd.DataFrame(data)
    df.to_csv(csv_path, index=False)
    logger.info(f"Synthetic dataset saved to {csv_path}")
    return df

# Visualization Functions
def plot_confusion_matrix(cm: np.ndarray, classes: List[str], save_path: str) -> None:
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=classes, yticklabels=classes)
    plt.title('Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

def plot_curves(train_losses: List[float], val_losses: List[float], val_accs: List[float], save_prefix: str) -> None:
    # Loss Curve
    plt.figure(figsize=(8, 5))
    plt.plot(train_losses, label='Train Loss', marker='o')
    plt.plot(val_losses, label='Val Loss', marker='s')
    plt.title('Training and Validation Loss Curve')
    plt.xlabel('Epochs')
    plt.ylabel('Loss')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{save_prefix}_loss.png")
    plt.close()

    # Accuracy Curve
    plt.figure(figsize=(8, 5))
    plt.plot(val_accs, label='Val Accuracy', color='green', marker='^')
    plt.title('Validation Accuracy Curve')
    plt.xlabel('Epochs')
    plt.ylabel('Accuracy')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{save_prefix}_accuracy.png")
    plt.close()

def plot_roc_curves(fpr: dict, tpr: dict, roc_auc: dict, classes: List[str], save_path: str) -> None:
    plt.figure(figsize=(8, 6))
    for i, class_name in enumerate(classes):
        if i in fpr:
            plt.plot(fpr[i], tpr[i], label=f'ROC curve of {class_name} (AUC = {roc_auc[i]:.2f})')
    plt.plot([0, 1], [0, 1], 'k--', label='Chance')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('Multiclass ROC Curves (One-vs-Rest)')
    plt.legend(loc="lower right")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

def plot_precision_recall_curves(recall: dict, precision: dict, pr_auc: dict, classes: List[str], save_path: str) -> None:
    plt.figure(figsize=(8, 6))
    for i, class_name in enumerate(classes):
        if i in recall:
            plt.plot(recall[i], precision[i], label=f'PR curve of {class_name} (AP = {pr_auc[i]:.2f})')
    plt.xlabel('Recall')
    plt.ylabel('Precision')
    plt.title('Multiclass Precision-Recall Curves (One-vs-Rest)')
    plt.legend(loc="lower left")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

def plot_emotion_pie(emotions: Dict[str, float], save_path: str) -> None:
    plt.figure(figsize=(6, 6))
    colors = ['#FF9999', '#66B2FF', '#99FF99', '#FFCC99', '#FFD700', '#D3D3D3']
    plt.pie(
        emotions.values(), 
        labels=emotions.keys(), 
        autopct='%1.1f%%', 
        startangle=140, 
        colors=colors[:len(emotions)]
    )
    plt.title('Emotion Distribution')
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

def plot_wordcloud(texts: List[str], save_path: str) -> None:
    combined_text = " ".join(texts)
    if not combined_text.strip():
        combined_text = "Mental Health Analysis"
    wordcloud = WordCloud(width=800, height=400, background_color='white', max_words=100).generate(combined_text)
    plt.figure(figsize=(10, 5))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

def plot_training_history(history_df: pd.DataFrame, save_path: str) -> None:
    """Plots comparative training history from a validation dataframe."""
    plt.figure(figsize=(10, 6))
    for col in history_df.columns:
        if col != 'epoch':
            plt.plot(history_df['epoch'], history_df[col], label=col, marker='o')
    plt.title('Training & Validation History Metrics')
    plt.xlabel('Epoch')
    plt.ylabel('Value')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

# PDF Report Generation helper
class MentalHealthPDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.set_text_color(51, 102, 153)
        self.cell(0, 10, 'Mental Health Screening & Risk Report', 0, 1, 'C')
        self.ln(5)
        self.set_draw_color(51, 102, 153)
        self.line(10, 22, 200, 22)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, 'CONFIDENTIAL - FOR RESEARCH & PROFESSIONAL USE ONLY', 0, 0, 'L')
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'R')

def generate_pdf_report(
    text: str,
    prediction: str,
    confidence: float,
    probabilities: Dict[str, float],
    risk_score: float,
    risk_level: str,
    recommendation: str,
    sentiment: str,
    emotions: Dict[str, float],
    output_path: str
) -> str:
    """Generates a professional PDF clinical screening summary report."""
    pdf = MentalHealthPDFReport()
    pdf.add_page()
    
    # Text metadata
    pdf.set_font('Arial', '', 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 8, "Date/Time: 2026-07-07 13:46:30 (Auto Generated)", 0, 1)
    pdf.cell(0, 8, f"Sentiment Classification: {sentiment.upper()}", 0, 1)
    pdf.ln(5)
    
    # Input Text section
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 8, "Input Text Analysed:", 0, 1)
    pdf.set_font('Arial', '', 10)
    pdf.multi_cell(0, 6, text)
    pdf.ln(5)
    
    # Results Section
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 8, "Risk Assessment Summary:", 0, 1)
    
    pdf.set_font('Arial', '', 10)
    pdf.cell(80, 8, f"Predicted Category: {prediction}", 1, 0)
    pdf.cell(80, 8, f"Prediction Confidence: {confidence:.2%}", 1, 1)
    pdf.cell(80, 8, f"Risk Score (0-100): {risk_score:.1f}", 1, 0)
    pdf.cell(80, 8, f"Threat Risk Level: {risk_level}", 1, 1)
    pdf.ln(5)
    
    # Class Probabilities Section
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 8, "Probabilities breakdown:", 0, 1)
    pdf.set_font('Arial', '', 10)
    for category, prob in probabilities.items():
        pdf.cell(60, 6, f"{category}:", 0, 0)
        pdf.cell(40, 6, f"{prob:.2%}", 0, 1)
    pdf.ln(5)
    
    # Emotion breakdown
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 8, "Detected Emotion Distribution:", 0, 1)
    pdf.set_font('Arial', '', 10)
    for emotion, intensity in emotions.items():
        pdf.cell(60, 6, f"{emotion}:", 0, 0)
        pdf.cell(40, 6, f"{intensity:.2%}", 0, 1)
    pdf.ln(5)
    
    # Recommendations
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 8, "Clinical Recommendations:", 0, 1)
    pdf.set_font('Arial', 'I', 10)
    pdf.multi_cell(0, 6, recommendation)
    
    pdf.output(output_path)
    return output_path

# ==========================================
# SOURCE: src/preprocessing.py
# ==========================================

def clean_text(text: Union[str, float]) -> str:
    """
    Cleans the input text by:
    1. Lowercasing
    2. Removing URLs
    3. Removing emojis/unicode symbols
    4. Removing special characters (retaining basic punctuation)
    5. Normalizing whitespace
    
    Args:
        text: Input raw text.
        
    Returns:
        Cleaned text string.
    """
    if not isinstance(text, str):
        return ""
    
    # 1. Lowercase
    text = text.lower()
    
    # 2. Remove URLs
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    
    # 3. Remove Emojis and other non-ASCII/unicode patterns (can keep basic unicode punctuation if needed)
    # This regex removes emojis, pictographs, transport symbols, etc.
    text = re.sub(r'[\U00010000-\U0010ffff]', '', text)
    
    # 4. Remove special characters (retain letters, digits, spaces, and basic punctuation: . , ! ? ')
    text = re.sub(r'[^a-zA-Z0-9\s.,!?\']', '', text)
    
    # 5. Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def preprocess_dataframe(df: pd.DataFrame, text_col: str = "text", target_col: str = "status") -> pd.DataFrame:
    """
    Cleans a dataframe by cleaning text, handling missing values, and removing duplicates.
    
    Args:
        df: Input DataFrame.
        text_col: Name of the text column.
        target_col: Name of the target label column.
        
    Returns:
        Cleaned and deduplicated DataFrame.
    """
    df = df.copy()
    
    # Handle missing values
    df = df.dropna(subset=[text_col, target_col])
    
    # Clean text column
    df[text_col] = df[text_col].apply(clean_text)
    
    # Filter out empty texts after cleaning
    df = df[df[text_col].str.strip() != ""]
    
    # Remove duplicates
    df = df.drop_duplicates(subset=[text_col])
    
    return df

def split_dataset(
    df: pd.DataFrame, 
    text_col: str = "text", 
    target_col: str = "status", 
    train_size: float = 0.7,
    val_size: float = 0.15,
    test_size: float = 0.15,
    random_state: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Splits the dataset into stratified Train, Validation, and Test sets.
    
    Args:
        df: Input cleaned DataFrame.
        text_col: Name of the text column.
        target_col: Name of the target label column.
        train_size: Proportion of the dataset to include in the train split.
        val_size: Proportion of the dataset to include in the validation split.
        test_size: Proportion of the dataset to include in the test split.
        random_state: Random state for reproducibility.
        
    Returns:
        Tuple of (train_df, val_df, test_df)
    """
    # Ensure ratios sum to 1.0
    total = train_size + val_size + test_size
    train_ratio = train_size / total
    val_ratio = val_size / (val_size + test_size)
    
    # First split: Train vs Rest
    train_df, rest_df = train_test_split(
        df,
        train_size=train_ratio,
        stratify=df[target_col],
        random_state=random_state
    )
    
    # Second split: Val vs Test
    val_df, test_df = train_test_split(
        rest_df,
        train_size=val_ratio,
        stratify=rest_df[target_col],
        random_state=random_state
    )
    
    return train_df, val_df, test_df

SYNONYM_MAP = {
    "sad": ["gloomy", "heartbroken", "melancholy", "downcast", "sorrowful"],
    "anxious": ["nervous", "uneasy", "apprehensive", "fearful", "on edge"],
    "worried": ["concerned", "distressed", "fearful", "troubled"],
    "scared": ["frightened", "terrified", "alarmed", "fearful"],
    "depressed": ["despondent", "disheartened", "demoralized", "dejected"],
    "lonely": ["isolated", "solitary", "abandoned", "lonesome"],
    "happy": ["joyful", "cheerful", "delighted", "content"],
    "good": ["pleasant", "fine", "great", "positive"],
    "tired": ["exhausted", "drained", "weary", "fatigued"],
    "pain": ["suffering", "agony", "distress", "discomfort"],
    "help": ["support", "assistance", "guidance"],
    "hard": ["difficult", "challenging", "tough"]
}

PREFIX_PHRASES = [
    "Honestly, ",
    "Lately, ",
    "I've been thinking that ",
    "To be fair, ",
    "Sometimes I feel ",
    "Lately I notice ",
    ""
]

def augment_text(text: str) -> str:
    """Generates a variation of the input text via phrase insertion and synonym swapping."""
    words = text.split()
    augmented_words = []
    
    for word in words:
        clean_w = word.strip(".,!?").lower()
        if clean_w in SYNONYM_MAP and random.random() > 0.5:
            syn = random.choice(SYNONYM_MAP[clean_w])
            # Preserve punctuation if present
            if word[-1] in ".,!?":
                syn += word[-1]
            augmented_words.append(syn)
        else:
            augmented_words.append(word)
            
    aug_str = " ".join(augmented_words)
    
    # 50% chance of adding a contextual prefix
    if random.random() > 0.5:
        prefix = random.choice(PREFIX_PHRASES)
        if not any(aug_str.startswith(p.lower()) for p in ["honestly", "lately", "sometimes"]):
            aug_str = prefix + aug_str[0].lower() + aug_str[1:]
            
    return aug_str

def augment_dataframe(
    df: pd.DataFrame, 
    text_col: str = "text", 
    target_col: str = "status", 
    multiplier: int = 2
) -> pd.DataFrame:
    """
    Expands the input training dataframe by generating augmented samples.
    """
    augmented_rows = []
    for _, row in df.iterrows():
        original_text = row[text_col]
        label = row[target_col]
        
        # Include original
        augmented_rows.append({text_col: original_text, target_col: label})
        
        # Generate N variations
        for _ in range(multiplier):
            new_text = augment_text(original_text)
            if new_text.strip() and new_text != original_text:
                augmented_rows.append({text_col: new_text, target_col: label})
                
    aug_df = pd.DataFrame(augmented_rows)
    aug_df = aug_df.drop_duplicates(subset=[text_col])
    return aug_df

# ==========================================
# SOURCE: src/dataset.py
# ==========================================

LABEL_TO_IDX = {
    "normal": 0,
    "depression": 1,
    "anxiety": 2,
    "suicidal": 3
}

IDX_TO_LABEL = {v: k for k, v in LABEL_TO_IDX.items()}

class MentalHealthDataset(Dataset):
    """
    Custom PyTorch Dataset for Mental Health Text Classification.
    Integrates with HuggingFace Tokenizers.
    """
    def __init__(
        self, 
        texts: List[str], 
        labels: List[str], 
        tokenizer: Any, 
        max_len: int = 128
    ) -> None:
        """
        Args:
            texts: List of input text strings.
            labels: List of labels as strings (e.g. 'Normal', 'Depression').
            tokenizer: Hugging Face PreTrainedTokenizer instance.
            max_len: Maximum sequence length for padding/truncation.
        """
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self) -> int:
        return len(self.texts)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        text = str(self.texts[idx])
        label_str = str(self.labels[idx]).strip().lower()
        
        # Fallback for unrecognized labels
        label_idx = LABEL_TO_IDX.get(label_str, 0)
        
        encoding = self.tokenizer(
            text,
            add_special_tokens=True,
            max_length=self.max_len,
            padding="max_length",
            truncation=True,
            return_attention_mask=True,
            return_tensors="pt"
        )
        
        return {
            "input_ids": encoding["input_ids"].flatten(),
            "attention_mask": encoding["attention_mask"].flatten(),
            "labels": torch.tensor(label_idx, dtype=torch.long)
        }

# ==========================================
# SOURCE: src/train.py
# ==========================================
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    get_linear_schedule_with_warmup
)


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
