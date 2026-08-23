import pandas as pd
from src.preprocessing import clean_text, preprocess_dataframe, split_dataset

def test_clean_text():
    # Test lowercase conversion
    assert clean_text("HELLO World") == "hello world"
    
    # Test URL removal
    assert clean_text("Check this out https://google.com links") == "check this out links"
    
    # Test emoji removal
    assert clean_text("Feeling super happy today! 😊✨") == "feeling super happy today!"
    
    # Test special characters removal (keeping punctuation)
    assert clean_text("What is this?! @#$ new-word.") == "what is this?! newword."
    
    # Test whitespace normalization
    assert clean_text("  too   many    spaces  ") == "too many spaces"

def test_preprocess_dataframe():
    data = {
        "text": ["Test raw post 😊", "Check this out https://google.com", None, "duplicate", "duplicate"],
        "status": ["Normal", "Anxiety", "Depression", "Normal", "Normal"]
    }
    df = pd.DataFrame(data)
    processed = preprocess_dataframe(df)
    
    # Check that duplicates and NaNs are removed
    assert len(processed) == 3
    # Check that text is cleaned
    assert "😊" not in processed.iloc[0]["text"]
    assert "https" not in processed.iloc[1]["text"]

def test_split_dataset():
    data = {
        "text": [f"Sentence variant {i}" for i in range(100)],
        "status": ["Normal", "Depression", "Anxiety", "Suicidal"] * 25
    }
    df = pd.DataFrame(data)
    train, val, test = split_dataset(df, train_size=0.7, val_size=0.15, test_size=0.15)
    
    assert len(train) == 70
    assert len(val) == 15
    assert len(test) == 15
