import torch
from torch.utils.data import Dataset
from typing import List, Dict, Union, Any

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
