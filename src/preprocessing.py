from __future__ import annotations
import re
import random
from typing import Tuple, List, Union, TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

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
    from sklearn.model_selection import train_test_split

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
                
    import pandas as pd

    aug_df = pd.DataFrame(augmented_rows)
    aug_df = aug_df.drop_duplicates(subset=[text_col])
    return aug_df
