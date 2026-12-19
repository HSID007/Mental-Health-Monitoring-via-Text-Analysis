import re
from typing import List, Tuple, Any

from src.preprocessing import clean_text


class TextExplainer:
    """
    Computes token-level importance scores (feature attribution) for text predictions
    using batched Leave-One-Out (LOO) perturbation for fast CPU/GPU execution.
    """

    def __init__(self, predictor: Any, batch_size: int = 16) -> None:
        self.predictor = predictor
        self.batch_size = batch_size

    def explain_text(self, text: str) -> List[Tuple[str, float]]:
        """
        Explains which words contributed to the prediction.
        Returns:
            List of tuples (word, score) where positive score means the word contributed
            positively to the predicted class probability.
        """
        cleaned = clean_text(text)
        words = [w for w in re.split(r'\s+', cleaned) if w.strip()]

        if not words:
            return []

        # Build all perturbed variants (skipping the empty string edge case if only 1 word)
        perturbed_texts = [
            " ".join(words[:idx] + words[idx + 1:])
            for idx in range(len(words))
        ]

        # Run base prediction + all perturbations in a single batched pass when supported
        if hasattr(self.predictor, "predict_batch"):
            all_results = self.predictor.predict_batch(
                [cleaned] + perturbed_texts,
                batch_size=self.batch_size
            )
            base_res = all_results[0]
            pert_results = all_results[1:]
        else:
            base_res = self.predictor.predict(cleaned)
            pert_results = [self.predictor.predict(pt) for pt in perturbed_texts]

        pred_class = base_res["prediction"]
        base_prob = base_res["probabilities"][pred_class]

        attributions = [
            (word, float(base_prob - pert_res["probabilities"][pred_class]))
            for word, pert_res in zip(words, pert_results)
        ]

        # Sort by absolute importance (highest first)
        attributions.sort(key=lambda x: abs(x[1]), reverse=True)
        return attributions
